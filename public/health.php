<?php
// Point de controle : utilise par Docker (HEALTHCHECK) et par les tests de fumee de la CI.
header('Content-Type: application/json; charset=utf-8');
require_once __DIR__ . '/../src/Stockage.php';
$ok = is_file(Stockage::fichier());
http_response_code($ok ? 200 : 503);
echo json_encode(['status' => $ok ? 'ok' : 'donnees-absentes', 'version' => config('APP_VERSION', 'dev'), 'php' => PHP_VERSION]);
