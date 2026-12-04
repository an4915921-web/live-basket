<?php
// Test de fumee : interroge une application EN MARCHE (serveur PHP local, conteneur Docker, mise en ligne).
//   php tests/smoke.php http://localhost:8080 [JETON_ADMIN]
// Sans JETON_ADMIN, seuls les tests en lecture sont faits.
$base = rtrim($argv[1] ?? 'http://localhost:8080', '/');
$jeton = $argv[2] ?? '';
$echecs = 0;

function appeler(string $url, ?string $json = null, array $entetes = []): array
{
    $ctx = stream_context_create(['http' => [
        'method' => $json === null ? 'GET' : 'POST',
        'header' => implode("\r\n", array_merge(['Content-Type: application/json'], $entetes)),
        'content' => $json ?? '',
        'ignore_errors' => true,
        'timeout' => 8,
    ]]);
    $corps = @file_get_contents($url, false, $ctx);
    $code = 0;
    foreach (($http_response_header ?? []) as $ligne) {
        if (preg_match('#^HTTP/\S+ (\d{3})#', $ligne, $m)) {
            $code = (int) $m[1];
        }
    }
    return [$code, (string) $corps];
}
function controle(string $nom, bool $ok): void
{
    global $echecs;
    echo ($ok ? '[ OK ] ' : '[ECHEC] ') . $nom . "\n";
    if (!$ok) {
        $echecs++;
    }
}

[$code, $corps] = appeler("$base/health.php");
controle('health.php repond 200 et "ok"', $code === 200 && (json_decode($corps, true)['status'] ?? '') === 'ok');
[$code, $corps] = appeler("$base/api/classement.php");
$data = json_decode($corps, true);
controle('classement.php repond 200 avec un classement', $code === 200 && !empty($data['classement']));
controle('la page d\'accueil repond 200', appeler("$base/index.html")[0] === 200);
[$code] = appeler("$base/api/matchs.php", json_encode(['dom' => 'X', 'ext' => 'Y', 'sd' => 80, 'se' => 70]));
controle('ajout sans jeton refuse (401)', $code === 401);
if ($jeton !== '') {
    $avant = (int) ($data['matchs'] ?? 0);
    [$code] = appeler("$base/api/matchs.php", json_encode(['dom' => 'Lions', 'ext' => 'Requins', 'sd' => 82, 'se' => 70]), ["X-Token: $jeton"]);
    controle('ajout avec jeton accepte (201)', $code === 201);
    [$code] = appeler("$base/api/matchs.php", json_encode(['dom' => 'A', 'ext' => 'A', 'sd' => 80, 'se' => 70]), ["X-Token: $jeton"]);
    controle('match invalide refuse (422)', $code === 422);
    $apres = (int) (json_decode(appeler("$base/api/classement.php")[1], true)['matchs'] ?? 0);
    controle('le nombre de matchs a augmente de 1', $apres === $avant + 1);
}
echo "----\n" . ($echecs === 0 ? "Application conforme\n" : "$echecs controle(s) en echec\n");
exit($echecs > 0 ? 1 : 0);
