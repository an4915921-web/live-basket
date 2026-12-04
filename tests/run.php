<?php
// Tests unitaires sans outil externe : php tests/run.php
// Code de sortie 0 = tout est vert, 1 = au moins un test echoue (c'est ce que lit la CI).
require_once __DIR__ . '/../src/Classement.php';
require_once __DIR__ . '/../src/Stockage.php';

$echecs = 0;
$total = 0;
function verifier(string $nom, bool $condition, string $detail = ''): void
{
    global $echecs, $total;
    $total++;
    if ($condition) {
        echo "[ OK ] $nom\n";
    } else {
        $echecs++;
        echo "[ECHEC] $nom" . ($detail !== '' ? " : $detail" : '') . "\n";
    }
}

$matchs = json_decode(file_get_contents(__DIR__ . '/../data/matchs.json'), true);
$c = Classement::calculer($matchs);
verifier('le classement contient 4 equipes', count($c) === 4, 'obtenu ' . count($c));
verifier('le leader est Lions', $c[0]['nom'] === 'Lions', 'obtenu ' . $c[0]['nom']);
verifier('Lions : 5 points, difference +25', $c[0]['pts'] === 5 && $c[0]['diff'] === 25);
verifier('egalite a 5 points : Aigles (+11) devant Requins (+7)', $c[1]['nom'] === 'Aigles' && $c[2]['nom'] === 'Requins');
verifier('le dernier est Panthères avec 3 points', $c[3]['nom'] === 'Panthères' && $c[3]['pts'] === 3);
verifier('Lions : 2 victoires sur 3 matchs', $c[0]['v'] === 2 && $c[0]['j'] === 3);

verifier('un match correct est accepte', Classement::erreurs_match(['dom' => 'A', 'ext' => 'B', 'sd' => '82', 'se' => '75']) === []);
verifier('une equipe contre elle-meme est refusee', count(Classement::erreurs_match(['dom' => 'A', 'ext' => 'A', 'sd' => 80, 'se' => 70])) === 1);
verifier('un score negatif est refuse', Classement::erreurs_match(['dom' => 'A', 'ext' => 'B', 'sd' => -1, 'se' => 70]) !== []);
verifier('un score non numerique est refuse', Classement::erreurs_match(['dom' => 'A', 'ext' => 'B', 'sd' => 'x', 'se' => 70]) !== []);
verifier("un match nul est refuse (pas d'egalite au basket)", Classement::erreurs_match(['dom' => 'A', 'ext' => 'B', 'sd' => 70, 'se' => 70]) !== []);

// Branche feature/stats-paniers
verifier('Lions : 227 paniers marques, 202 encaisses', $c[0]['pm'] === 227 && $c[0]['pe'] === 202);
verifier('pm - pe = diff pour chaque equipe', array_sum(array_map(fn($e) => $e['pm'] - $e['pe'] === $e['diff'] ? 0 : 1, $c)) === 0);

// Stockage : on travaille dans un dossier temporaire pour ne pas toucher aux vraies donnees.
$tmp = sys_get_temp_dir() . '/livebasket_' . bin2hex(random_bytes(4));
mkdir($tmp);
putenv("DATA_DIR=$tmp");
verifier('stockage vide : liste vide', Stockage::lire() === []);
Stockage::ajouter(['dom' => 'A', 'ext' => 'B', 'sd' => '83', 'se' => '75']);
$lu = Stockage::lire();
verifier('un match ajoute est relu', count($lu) === 1 && $lu[0]['sd'] === 83);
unlink($tmp . '/matchs.json');
rmdir($tmp);

echo "----\n";
echo $total - $echecs . "/$total tests reussis\n";
exit($echecs > 0 ? 1 : 0);