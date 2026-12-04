<?php
// GET  /api/matchs.php : la liste des matchs.
// POST /api/matchs.php : ajoute un match (JSON ou formulaire) ; en-tete X-Token obligatoire.
header('Content-Type: application/json; charset=utf-8');
require_once __DIR__ . '/../../src/Classement.php';
require_once __DIR__ . '/../../src/Stockage.php';

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    echo json_encode(Stockage::lire(), JSON_UNESCAPED_UNICODE);
    exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['erreur' => 'methode non autorisee']);
    exit;
}
$jeton = config('ADMIN_TOKEN');
$recu = $_SERVER['HTTP_X_TOKEN'] ?? '';
if ($jeton === '' || !hash_equals($jeton, $recu)) {
    http_response_code(401);
    echo json_encode(['erreur' => 'jeton absent ou invalide']);
    exit;
}
$corps = json_decode((string) file_get_contents('php://input'), true);
$match = is_array($corps) ? $corps : $_POST;
$erreurs = Classement::erreurs_match($match);
if ($erreurs) {
    http_response_code(422);
    echo json_encode(['erreur' => $erreurs], JSON_UNESCAPED_UNICODE);
    exit;
}
Stockage::ajouter($match);
http_response_code(201);
echo json_encode(['ok' => true, 'matchs' => count(Stockage::lire())]);
