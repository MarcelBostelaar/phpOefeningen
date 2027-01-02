<?php

$requestUri = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);

// Route file_executor requests to its own front controller.
if (
    $requestUri === '/file_executor' ||
    str_starts_with($requestUri, '/file_executor/')
) {
    $_SERVER['REQUEST_URI'] = substr($requestUri, strlen('/file_executor')) ?: '/';
    global $subpath;
    $subpath = "file_executor";
    require __DIR__ . '/file_executor/index.php';
    exit;
}

global $excercise_url;
$excercise_url = "/file_executor/test.php";
require __DIR__ . '/excercise.php';