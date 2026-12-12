<?php

ini_set('display_errors', '0');
require_once __DIR__ . '/cors_config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Allow: POST, OPTIONS');
    http_response_code(405);
    echo json_encode(['message' => 'Send a POST request.']);
    exit;
}

$isSeller = ($_SESSION['role'] ?? '') === 'seller' && !empty($_SESSION['user_id']);
session_write_close();

if (strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') {
    http_response_code(415);
    echo json_encode(['message' => 'Send the question as JSON.']);
    exit;
}

$payload = json_decode(file_get_contents('php://input', false, null, 0, 8193), true);
$storefront = ($payload['surface'] ?? '') === 'storefront';
if (!$storefront && !$isSeller) {
    http_response_code(401);
    echo json_encode(['message' => 'Sign in as a seller to use the seller assistant.']);
    exit;
}

$question = is_string($payload['question'] ?? null) ? trim($payload['question']) : '';
if ($question === '' || mb_strlen($question, 'UTF-8') > 500) {
    http_response_code(422);
    echo json_encode(['message' => 'Enter a question between 1 and 500 characters.']);
    exit;
}

if ($storefront) {
    $ratePath = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'agrilink-catalog-'
        . hash('sha256', $_SERVER['REMOTE_ADDR'] ?? 'local') . '.json';
    $rateFile = @fopen($ratePath, 'c+');
    if (!$rateFile || !flock($rateFile, LOCK_EX)) {
        http_response_code(503);
        echo json_encode(['message' => 'AgriLink AI Assistant is temporarily unavailable.']);
        exit;
    }
    $window = intdiv(time(), 60);
    $previous = json_decode(stream_get_contents($rateFile), true);
    $count = ($previous['window'] ?? null) === $window ? ($previous['count'] ?? 0) : 0;
    if ($count < 12) {
        rewind($rateFile);
        ftruncate($rateFile, 0);
        fwrite($rateFile, json_encode(['window' => $window, 'count' => $count + 1]));
    }
    fclose($rateFile);
    if ($count >= 12) {
        header('Retry-After: ' . (60 - time() % 60));
        http_response_code(429);
        echo json_encode(['message' => 'Too many questions. Please wait a minute and try again.']);
        exit;
    }
}

$curl = curl_init($storefront ? 'http://127.0.0.1:8000/public/ask' : 'http://127.0.0.1:8000/ask');
curl_setopt_array($curl, [
    CURLOPT_POST => true,
    CURLOPT_HTTPHEADER => ['Content-Type: application/json', 'Accept: application/json'],
    CURLOPT_POSTFIELDS => json_encode(['question' => $question]),
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_CONNECTTIMEOUT => 2,
    CURLOPT_TIMEOUT => 55,
]);
$body = curl_exec($curl);
$status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);
curl_close($curl);

$response = is_string($body) ? json_decode($body, true) : null;
if ($storefront && ($status === 0 || $status >= 500)) {
    $response = publicCatalogSearch($question);
    if ($response !== null) {
        $status = 200;
    }
}
if ($status === 200 && is_string($response['answer'] ?? null)
    && is_array($response['columns'] ?? null) && is_array($response['rows'] ?? null)) {
    $products = $storefront ? publicProductCards($response['rows']) : [];
    echo json_encode([
        'answer' => $response['answer'],
        'columns' => $response['columns'],
        'rows' => $response['rows'],
        'products' => $products,
    ]);
    exit;
}

if ($status === 422) {
    http_response_code(422);
    echo json_encode([
        'message' => is_string($response['detail'] ?? null)
            ? $response['detail']
            : 'Try asking about products, prices, stock, or categories.',
    ]);
    exit;
}

http_response_code(503);
echo json_encode(['message' => 'Catalog Assistant is temporarily unavailable. Please try again.']);

function publicCatalogSearch(string $question): ?array
{
    $question = trim($question, " \t\r\n?!.");
    if (preg_match('/^show the cheapest available products priced below \$?(\d+(?:\.\d{1,2})?)$/i', $question, $match)) {
        $condition = "price < ? AND availability = 'In stock'";
        $parameters = [$match[1]];
    } elseif (preg_match('/^(?:show(?: me)?|find|list|which) (?:available )?([\p{L}\p{N}][\p{L}\p{N} -]{0,38}) products(?: that are in stock| are in stock| in stock)?$/iu', $question, $match)) {
        $condition = '(product_name LIKE ? OR category LIKE ?)';
        $parameters = array_fill(0, 2, '%' . trim($match[1]) . '%');
        if (preg_match('/\b(?:available|in stock)\b/i', $question)) {
            $condition .= " AND availability = 'In stock'";
        }
    } else {
        return null;
    }

    require __DIR__ . '/db.php';
    try {
        $statement = $conn->prepare(
            "SELECT id AS product_id, product_name, price, availability
             FROM ai_public_products
             WHERE price IS NOT NULL AND $condition
             ORDER BY (availability = 'In stock') DESC, price ASC, id ASC
             LIMIT 8"
        );
        $statement->execute($parameters);
        $rows = $statement->fetchAll(PDO::FETCH_ASSOC);
        return [
            'answer' => $rows ? 'Here are matching products from the catalog.' : 'No products matched that search.',
            'columns' => ['product_id', 'product_name', 'price', 'availability'],
            'rows' => $rows,
        ];
    } catch (PDOException $error) {
        error_log('Catalog assistant fallback search failed.');
        return null;
    }
}

function publicProductCards(array $rows): array
{
    $ids = [];
    foreach ($rows as $row) {
        $id = filter_var($row['product_id'] ?? null, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]]);
        if ($id !== false && is_string($row['product_name'] ?? null)) {
            $ids[$id] = $id;
        }
    }
    if (!$ids) {
        return [];
    }

    require __DIR__ . '/db.php';
    require_once __DIR__ . '/services/OfferPricing.php';
    $ids = array_slice(array_values($ids), 0, 8);
    $placeholders = implode(', ', array_fill(0, count($ids), '?'));

    try {
        $statement = $conn->prepare(
            "SELECT p.id, p.product_name, p.price, p.stock, p.special_offer, p.product_images,
                   (SELECT ROUND(AVG(r.rating), 2) FROM reviews r WHERE r.product_id = p.id) AS rating
             FROM products p
             WHERE p.status = 'active' AND p.price IS NOT NULL AND p.id IN ($placeholders)"
        );
        $statement->execute($ids);
        $products = [];
        foreach ($statement->fetchAll(PDO::FETCH_ASSOC) as $product) {
            $imagePaths = json_decode($product['product_images'] ?? '', true);
            $image = is_string($imagePaths[0] ?? null)
                ? ltrim(preg_replace('#^https?://[^/]+/#i', '', $imagePaths[0]), '/')
                : '';
            $offers = OfferPricing::compute((float) $product['price'], 1, $product['special_offer']);
            $products[(int) $product['id']] = [
                'id' => (int) $product['id'],
                'name' => trim($product['product_name']),
                'price' => $offers['unit_price'],
                'in_stock' => (int) $product['stock'] > 0,
                'rating' => $product['rating'] !== null ? (float) $product['rating'] : null,
                'image_path' => str_starts_with($image, 'uploads/products/') ? $image : null,
            ];
        }
        return array_values(array_filter(array_map(static fn ($id) => $products[$id] ?? null, $ids)));
    } catch (PDOException $error) {
        error_log('Could not load catalog assistant product cards.');
        return [];
    }
}
