<?php
// GET /api/classement.php : le classement calcule, au format JSON.
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
require_once __DIR__ . '/../../src/Classement.php';
require_once __DIR__ . '/../../src/Stockage.php';
$matchs = Stockage::lire();
echo json_encode([
    'titre'      => config('APP_TITRE', 'Tournoi de Basket'),
    'matchs'     => count($matchs),
    'classement' => Classement::calculer($matchs),
], JSON_UNESCAPED_UNICODE);
