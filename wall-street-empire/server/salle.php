<?php
/* Wall Street Empire : salle de jeu à plusieurs pour un hébergement web simple (PHP, sans liaison permanente).
   Mêmes règles et mêmes messages que server.js, mais chaque navigateur interroge ce fichier une fois par seconde.
   POST { code, token, v, g, e, m: [messages] } → { m: [messages] }. v : version de la salle déjà vue ; g : départ reçu ; e : fin reçue.
   Une salle = un petit fichier JSON hors du dossier public, verrouillé pendant la lecture et l'écriture, effacé quand la salle est vide.
   Aucune donnée personnelle : pseudo choisi et nettoyé, aucun compte, aucune adresse gardée. */
declare(strict_types=1);
error_reporting(0);
const CASTES = ['industriel', 'promoteur', 'banquier', 'negociant', 'agriculteur', 'innovateur'];
const STARTS = ['moyenne', 'zero', 'petite', 'ville'], TARGETS = [100000000, 250000000, 500000000, 1000000000];
const MAX_HUMANS = 8, MAX_SEATS = 6, MAX_ROOMS = 300, OFF_MS = 7000, LOBBY_MS = 300000;
const AB = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
header('content-type: application/json; charset=utf-8'); header('cache-control: no-store'); header('x-content-type-options: nosniff');
function now(): int { return (int) floor(microtime(true) * 1000); }
function out(array $m): void { echo json_encode(['m' => $m], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE); exit; }
function er(string $code, string $msg): array { return ['t' => 'err', 'code' => $code, 'msg' => $msg]; }
function num($v, float $lo, float $hi, float $d): float { return is_numeric($v) && is_finite((float) $v) ? min($hi, max($lo, (float) $v)) : $d; }
function cleanName($s, int $i): string {
  $s = is_string($s) ? mb_substr($s, 0, 200) : '';
  $s = (string) preg_replace('/<[^>]*>/u', '', $s); $s = (string) preg_replace('/[\x{0000}-\x{001f}\x{007f}-\x{009f}\x{200b}-\x{200f}\x{2028}-\x{202e}\x{2060}-\x{206f}<>&"\'`\\\\]/u', '', $s);
  $s = trim(mb_substr(trim((string) preg_replace('/\s+/u', ' ', $s)), 0, 20)); return $s !== '' ? $s : 'Joueur ' . max(1, $i);
}
function dirSalles(): string {
  $d = getenv('WSE_SALLES') ?: dirname(__DIR__) . '/wse_salles';
  if (!is_dir($d) && !@mkdir($d, 0700, true)) { $d = sys_get_temp_dir() . '/wse_salles'; if (!is_dir($d)) @mkdir($d, 0700, true); }
  return $d;
}
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'GET') { echo '{"ok":1}'; exit; }
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST' || (int) ($_SERVER['CONTENT_LENGTH'] ?? 0) > 16384) { http_response_code(400); exit; }
$in = json_decode((string) file_get_contents('php://input', false, null, 0, 16384), true, 12); if (!is_array($in)) { http_response_code(400); exit; }
$T = now(); $DIR = dirSalles(); $F = null; $R = null; $res = []; $me = null;
$file = fn(string $c): string => $GLOBALS['DIR'] . '/' . $c . '.json';
function openRoom(string $code): bool {
  global $F, $R, $file; if (!preg_match('/^[A-Z0-9]{4,5}$/', $code) || !is_file($file($code))) return false;
  $F = @fopen($file($code), 'r+'); if (!$F || !flock($F, LOCK_EX)) { $F = null; return false; }
  $x = json_decode((string) stream_get_contents($F), true); if (!is_array($x) || !is_file($file($code))) { fclose($F); $F = null; return false; }
  $R = $x; return true;
}
function saveRoom(): void { global $F, $R; if (!$F) return; $j = json_encode($R, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE); if ($j === false) return; rewind($F); fwrite($F, $j); ftruncate($F, strlen($j)); fflush($F); flock($F, LOCK_UN); fclose($F); $F = null; }
function idx(string $k, $v): int { global $R; foreach ($R['players'] as $i => $p) if (hash_equals((string) $p[$k], (string) $v)) return $i; return -1; }
function on(array $p): bool { global $T; return empty($p['left']) && $T - $p['seen'] < OFF_MS; }
function bump(): void { global $R; $R['ver']++; }
function fixHost(): void { global $R; foreach ($R['players'] as $p) if ($p['pid'] === $R['host'] && empty($p['left'])) return; $h = null; foreach ($R['players'] as $p) if (empty($p['left']) && ($h === null || (on($p) && !on($h)))) $h = $p; $R['host'] = $h ? $h['pid'] : null; }
function seats(): array {
  global $R; $s = []; $tk = []; foreach ($R['players'] as $p) { $s[] = ['caste' => $p['caste'], 'ctrl' => 'human', 'pid' => $p['pid'], 'name' => $p['name']]; $tk[$p['caste']] = 1; }
  $free = array_values(array_filter(CASTES, fn($k) => !isset($tk[$k]))); $sd = $R['set']['seed']; usort($free, fn($a, $b) => crc32($sd . $a) <=> crc32($sd . $b));
  foreach (array_slice($free, 0, max(0, min(MAX_SEATS, $R['set']['total']) - count($s))) as $k) $s[] = ['caste' => $k, 'ctrl' => 'ai'];
  usort($s, fn($a, $b) => array_search($a['caste'], CASTES, true) <=> array_search($b['caste'], CASTES, true)); return $s;
}
function board(): array {
  global $R; $rows = [];
  foreach ($R['seats'] ?? [] as $i => $s) {
    if ($s['ctrl'] === 'human') { $j = idx('pid', $s['pid']); $p = $j >= 0 ? $R['players'][$j] : null; $x = $p['last'] ?? [];
      $rows[] = ['kind' => 'human', 'pid' => $s['pid'], 'name' => $s['name'], 'caste' => $s['caste'], 'w' => round($x['w'] ?? 0), 'cash' => round($x['cash'] ?? 0), 'pop' => $x['pop'] ?? 0, 'day' => $x['day'] ?? 0, 'st' => !$p || !empty($p['left']) ? 'left' : (!on($p) ? 'off' : ($x['st'] ?? 'play')), 'on' => $p && on($p)]; }
    else { $v = []; foreach ($R['players'] as $p) if (isset($p['last']['ai'][$s['caste']])) $v[] = $p['last']['ai'][$s['caste']]; $w = $v ? array_sum($v) / count($v) : ($s['lw'] ?? 0); $R['seats'][$i]['lw'] = $w; $rows[] = ['kind' => 'ai', 'name' => '', 'caste' => $s['caste'], 'w' => round($w), 'cash' => 0, 'st' => 'ai', 'on' => true]; }
  }
  usort($rows, fn($a, $b) => $b['w'] <=> $a['w']); foreach ($rows as $i => &$r) $r['rank'] = $i + 1; return $rows;
}
function tick(): void {   // ce que server.js fait chaque seconde : ici, à chaque visite
  global $R, $T; $o = ''; foreach ($R['players'] as $p) $o .= on($p) ? '1' : '0';
  if ($R['phase'] === 'lobby') { $n = count($R['players']); $R['players'] = array_values(array_filter($R['players'], fn($p) => $GLOBALS['T'] - $p['seen'] < LOBBY_MS)); if (count($R['players']) !== $n) bump(); }
  if (($R['ons'] ?? '') !== $o) { $R['ons'] = $o; if ($R['phase'] === 'lobby') foreach ($R['players'] as &$p) if (!on($p)) $p['ready'] = false; unset($p); bump(); }
  fixHost();
  if ($R['phase'] === 'play' && $T >= $R['t0']) { $b = board(); $top = $b[0] ?? null; $why = $top && $top['w'] >= $R['set']['target'] ? 'target' : ($T >= $R['endAt'] ? 'time' : ''); if ($why) { $R['phase'] = 'end'; $R['end'] = ['why' => $why, 'at' => $T, 'rows' => $b, 'winner' => $top]; bump(); } }
}
function view(): array {
  global $R, $T; return ['code' => $R['code'], 'phase' => $R['phase'], 'host' => $R['host'], 'set' => $R['set'], 'seats' => $R['seats'], 't0' => $R['t0'], 'endAt' => $R['endAt'], 'now' => $T,
    'players' => array_map(fn($p) => ['pid' => $p['pid'], 'name' => $p['name'], 'caste' => $p['caste'], 'ready' => $p['ready'], 'on' => on($p), 'host' => $p['pid'] === $GLOBALS['R']['host']], $R['players'])];
}
function player(string $name): array { global $T; return ['pid' => bin2hex(random_bytes(4)), 'token' => bin2hex(random_bytes(16)), 'name' => $name, 'caste' => null, 'ready' => false, 'seen' => $T, 'left' => false, 'last' => null, 'lastAt' => 0]; }
function joined(array $p, bool $resume = false): array { global $R; return ['t' => 'joined', 'code' => $R['code'], 'pid' => $p['pid'], 'token' => $p['token'], 'host' => $R['host'] === $p['pid'], 'resume' => $resume]; }
function sweep(): int {   // ménage : salles sans visite depuis 10 min (30 min en partie)
  global $T, $DIR; $n = 0; foreach (glob($DIR . '/*.json') ?: [] as $f) { $a = time() - (int) @filemtime($f); if ($a > 1800) @unlink($f); elseif ($a > 600) { $x = json_decode((string) @file_get_contents($f), true); if (($x['phase'] ?? '') !== 'play') @unlink($f); else $n++; } else $n++; } return $n;
}
$msgs = is_array($in['m'] ?? null) ? array_slice(array_filter($in['m'], 'is_array'), 0, 20) : [];
if (!empty($in['code']) && !empty($in['token']) && is_string($in['code']) && is_string($in['token'])) { if (openRoom($in['code'])) { $i = idx('token', $in['token']); if ($i >= 0) { $me = $R['players'][$i]['pid']; $R['players'][$i]['seen'] = $T; $R['players'][$i]['left'] = false; } } if ($me === null) { if ($F) saveRoom(); out([er('noroom', 'Salle introuvable : vérifie le code.')]); } }
foreach ($msgs as $o) {
  $t = $o['t'] ?? '';
  if ($t === 'ping') { $res[] = ['t' => 'pong', 'now' => $T]; continue; }
  if ($t === 'create' || $t === 'join') {
    if ($me !== null) { $res[] = er('role', 'Tu es déjà dans une salle.'); continue; }
    if ($t === 'create') {
      if (sweep() >= MAX_ROOMS) { $res[] = er('busy', 'Serveur complet : réessaie plus tard.'); continue; }
      for ($k = 0; $k < 40 && !$F; $k++) { $c = ''; for ($i = 0; $i < 4; $i++) $c .= AB[random_int(0, strlen(AB) - 1)]; $F = @fopen($file($c), 'x+') ?: null; }
      if (!$F) { $res[] = er('busy', 'Aucune salle disponible : réessaie plus tard.'); continue; } flock($F, LOCK_EX);
      $p = player(cleanName($o['name'] ?? '', 1)); $me = $p['pid'];
      $R = ['code' => $c, 'phase' => 'lobby', 'ver' => 1, 'host' => $me, 'players' => [$p], 'seats' => null, 't0' => 0, 'endAt' => 0, 'end' => null, 'set' => ['lv' => 4, 'dur' => 90, 'easy' => false, 'total' => 6, 'target' => 1000000000, 'start' => 'moyenne', 'seed' => random_int(1, 0x7fffffff)]];
      $res[] = joined($p); continue;
    }
    $c = substr((string) preg_replace('/[^A-Z0-9]/', '', strtoupper(is_string($o['code'] ?? null) ? $o['code'] : '')), 0, 5);
    if (!openRoom($c)) { $res[] = er('noroom', 'Salle introuvable : vérifie le code.'); continue; }
    $i = is_string($o['token'] ?? null) && $o['token'] !== '' ? idx('token', $o['token']) : -1;
    if ($i >= 0) { $R['players'][$i]['seen'] = $T; $R['players'][$i]['left'] = false; $me = $R['players'][$i]['pid']; $res[] = joined($R['players'][$i], true); continue; }
    if ($R['phase'] !== 'lobby') { saveRoom(); $R = null; $res[] = er('started', 'La partie de cette salle a déjà commencé.'); continue; }
    if (count($R['players']) >= MAX_HUMANS) { saveRoom(); $R = null; $res[] = er('full', 'Salle complète (8 joueurs au plus).'); continue; }
    $n = count($R['players']) + 1; $nm = cleanName($o['name'] ?? '', $n); foreach ($R['players'] as $q) if ($q['name'] === $nm) { $nm = cleanName(mb_substr($nm, 0, 17) . ' ' . $n, $n); break; }
    $p = player($nm); $R['players'][] = $p; $me = $p['pid']; bump(); $res[] = joined($p); continue;
  }
  if ($me === null) { $res[] = er('noroom', 'Rejoins d\'abord une salle.'); continue; }
  $i = idx('pid', $me); if ($i < 0) break; $P = &$R['players'][$i]; $lobby = $R['phase'] === 'lobby';
  if ($t === 'caste') {
    $k = $o['caste'] ?? null; if (!$lobby) $res[] = er('phase', 'La partie a commencé : la caste ne change plus.'); elseif ($k !== null && !in_array($k, CASTES, true)) $res[] = er('caste', 'Caste inconnue.');
    else { $q = []; foreach ($R['players'] as $x) if ($k !== null && $x['pid'] !== $me && $x['caste'] === $k) $q[] = $x['name']; if (count($q) >= (count($R['players']) > count(CASTES) ? 2 : 1)) $res[] = er('caste_taken', 'Cette caste est déjà prise par ' . implode(' et ', $q) . '.'); else { $P['caste'] = $k; $P['ready'] = false; bump(); } }
  } elseif ($t === 'ready') { if ($lobby) { if (!empty($o['on']) && !$P['caste']) $res[] = er('nocaste', 'Choisis d\'abord ta caste.'); else { $P['ready'] = !empty($o['on']); bump(); } } }
  elseif ($t === 'name') { if ($lobby) { $P['name'] = cleanName($o['name'] ?? '', $i + 1); bump(); } }
  elseif ($t === 'settings') {
    if ($R['host'] !== $me) $res[] = er('host', 'Seul l\'hôte règle la partie.');
    elseif ($lobby) { $s = &$R['set']; $x = is_array($o['set'] ?? null) ? $o['set'] : []; $md = (float) (getenv('MP_MIN_DUR_MIN') ?: 5);
      if (isset($x['lv'])) $s['lv'] = (int) round(num($x['lv'], 1, 8, $s['lv'])); if (isset($x['dur'])) $s['dur'] = num($x['dur'], $md, 180, $s['dur']); if (isset($x['easy'])) $s['easy'] = (bool) $x['easy'];
      if (isset($x['total'])) $s['total'] = (int) round(num($x['total'], 3, MAX_SEATS, $s['total'])); if (isset($x['target']) && is_numeric($x['target']) && in_array((int) $x['target'], TARGETS, true)) $s['target'] = (int) $x['target'];
      if (isset($x['start']) && in_array($x['start'], STARTS, true)) $s['start'] = $x['start']; if (isset($x['seed'])) $s['seed'] = (int) round(num($x['seed'], 1, 0x7fffffff, $s['seed'])); unset($s);
      foreach ($R['players'] as &$q) $q['ready'] = false; unset($q); bump(); }
  } elseif ($t === 'start') {
    $on = array_values(array_filter($R['players'], 'on'));
    if ($R['host'] !== $me) $res[] = er('host', 'Seul l\'hôte lance la partie.'); elseif ($lobby) { if (count($on) < 2) $res[] = er('few', 'Il faut au moins 2 joueurs humains.'); elseif (array_filter($on, fn($q) => !$q['caste'] || !$q['ready'])) $res[] = er('notready', 'Tous les joueurs doivent choisir une caste et être prêts.');
      else { unset($P); $R['players'] = $on; $R['seats'] = seats(); $R['phase'] = 'play'; $R['t0'] = $T + 4000; $R['endAt'] = $R['t0'] + (int) ($R['set']['dur'] * 60000); bump(); } }
  } elseif ($t === 'state') {
    if ($R['phase'] === 'play' && $T - $P['lastAt'] >= 700) { $ai = []; foreach (CASTES as $k) if (is_array($o['ai'] ?? null) && isset($o['ai'][$k])) $ai[$k] = num($o['ai'][$k], -1e13, 1e14, 0);
      $P['lastAt'] = $T; $P['last'] = ['w' => num($o['w'] ?? 0, -1e13, 1e14, 0), 'cash' => num($o['cash'] ?? 0, -1e13, 1e14, 0), 'pop' => (int) num($o['pop'] ?? 0, 0, 1e8, 0), 'day' => (int) num($o['day'] ?? 0, 0, 1e6, 0), 'st' => in_array($o['st'] ?? '', ['play', 'pause', 'done', 'fail'], true) ? $o['st'] : 'play', 'ai' => $ai]; }
  } elseif ($t === 'leave') { unset($P); if ($lobby) array_splice($R['players'], $i, 1); else $R['players'][$i]['left'] = true; fixHost(); bump(); if ($R['players']) saveRoom(); else { @unlink($file($R['code'])); fclose($F); $F = null; } out(array_merge($res, [['t' => 'left']])); }
  else $res[] = er('bad', 'Message inconnu.');
  unset($P);
}
if ($me !== null && $R) {
  tick(); $joined = (bool) array_filter($res, fn($m) => $m['t'] === 'joined');
  if ($joined || (int) ($in['v'] ?? 0) !== $R['ver']) $res[] = ['t' => 'room', 'room' => view(), 'v' => $R['ver']];
  if ($R['phase'] === 'play') {
    if (empty($in['g'])) $res[] = ['t' => 'start', 'code' => $R['code'], 'resume' => $T >= $R['t0'], 'seed' => $R['set']['seed'], 'set' => $R['set'], 'seats' => $R['seats'], 'in' => max(0, $R['t0'] - $T), 'left' => max(0, $R['endAt'] - $T), 'now' => $T];
    if ($T >= $R['t0']) $res[] = ['t' => 'board', 'code' => $R['code'], 'el' => $T - $R['t0'], 'left' => max(0, $R['endAt'] - $T), 'rows' => board(), 'target' => $R['set']['target']];
  } elseif ($R['phase'] === 'end' && empty($in['e'])) $res[] = ['t' => 'end', 'why' => $R['end']['why'], 'rows' => $R['end']['rows'], 'winner' => $R['end']['winner'], 'code' => $R['code']];
  saveRoom();
}
out($res);
