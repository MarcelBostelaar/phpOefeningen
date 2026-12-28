<?php
require "structure.php";
//This file handles requests for either the original solution or the result of a filled in answer

$solutionsfolder = "temp/examples";
$studentfolder = "temp/student";

function copy_directory($source, $destination)
{
    if (!is_dir($source)) {
        return;
    }
    if (!is_dir($destination)) {
        mkdir($destination, 0777, true);
    }

    foreach (scandir($source) as $item) {
        if ($item === '.' || $item === '..') {
            continue;
        }

        $sourcePath = $source . DIRECTORY_SEPARATOR . $item;
        $destinationPath = $destination . DIRECTORY_SEPARATOR . $item;
        if (is_dir($sourcePath)) {
            copy_directory($sourcePath, $destinationPath);
        } elseif (is_file($sourcePath) && !file_exists($destinationPath)) {
            copy($sourcePath, $destinationPath);
        }
    }
}

function remove_prefix($path, $prefix)
{
    $path = '/' . trim(str_replace('\\', '/', $path), '/');
    $prefix = '/' . trim(str_replace('\\', '/', $prefix), '/');
    if ($prefix === '/') {
        return trim($path, '/');
    }
    if ($path === $prefix) {
        return '';
    }
    if (substr($path, 0, strlen($prefix) + 1) === $prefix . '/') {
        return substr($path, strlen($prefix) + 1);
    }
    return trim($path, '/');
}

function request_path()
{
    $requestUri = isset($_SERVER['REQUEST_URI']) ? $_SERVER['REQUEST_URI'] : '/';
    $path = parse_url($requestUri, PHP_URL_PATH);
    $scriptName = isset($_SERVER['SCRIPT_NAME']) ? $_SERVER['SCRIPT_NAME'] : '';

    $scriptName = str_replace('\\', '/', $scriptName);
    $requestPath = str_replace('\\', '/', $path);
    if ($scriptName !== '' && substr($requestPath, 0, strlen($scriptName)) === $scriptName) {
        $requestPath = substr($requestPath, strlen($scriptName));
    } else {
        $projectDirectory = dirname($scriptName);
        $requestPath = remove_prefix($requestPath, $projectDirectory);
    }

    return trim(rawurldecode($requestPath), '/');
}

function normalize_route($route)
{
    $segments = array_values(array_filter(explode('/', trim((string) $route, '/')), function ($segment) {
        return $segment !== '';
    }));

    $safe = [];
    foreach ($segments as $segment) {
        if ($segment === '.' || $segment === '..') {
            continue;
        }
        $safe[] = rawurldecode($segment);
    }
    return implode('/', $safe);
}

function split_route($route)
{
    $route = normalize_route($route);
    $segments = $route === '' ? [] : explode('/', $route);
    $solutionArg = [];

    if (!empty($segments)) {
        $first = strtolower($segments[0]);
        if (in_array($first, ['solution', 'solutions', 'example', 'examples'], true)) {
            $solutionArg = array_shift($segments);
        } elseif (count($segments) > 1) {
            $last = strtolower(end($segments));
            if (in_array($last, ['solution', 'solutions', 'example', 'examples'], true)) {
                $solutionArg = array_pop($segments);
            }
        }
    }

    if (!empty($segments) && strtolower($segments[0]) === 'student') {
        array_shift($segments);
    }

    return [
        'url' => implode('/', $segments),
        'solution' => $solutionArg
    ];
}

function redirect_to($path, $status)
{
    $path = ltrim(str_replace(DIRECTORY_SEPARATOR, '/', $path), '/');
    $scriptName = isset($_SERVER['SCRIPT_NAME']) ? str_replace('\\', '/', $_SERVER['SCRIPT_NAME']) : '/';
    $projectBase = rtrim(dirname($scriptName), '/');
    if ($projectBase === '.' || $projectBase === '/') {
        $projectBase = '';
    }
    $path = ($projectBase === '' ? '/' : $projectBase . '/') . $path;
    if (PHP_SAPI !== 'cli') {
        header('Location: ' . $path, true, $status);
    }
    exit;
}

// Check if "temp/examples" and "temp/student" exist; if not, copy "excercises_build" to them.
copy_directory("excercises_build", $solutionsfolder);
copy_directory("excercises_build", $studentfolder);

$route = split_route(request_path());
$url_base = normalize_route($route['url']);
$solution_arg = $route['solution'];

if ($url_base === '') {
    http_response_code(404);
    exit;
}

// Solution path
if ($solution_arg) {
    $solutionPath = $solutionsfolder . DIRECTORY_SEPARATOR . $url_base;
    if (is_file($solutionPath)) {
        //Static file, permanent redirect
        redirect_to($solutionPath, 308);
    }

    $jsonPath = $solutionPath . '.json';
    if (!is_file($jsonPath)) {
        http_response_code(404);
        exit;
    }

    $parsedFile = ParsedFile::from_json(file_get_contents($jsonPath));
    $directory = dirname($solutionPath);
    file_put_contents($solutionPath, $parsedFile->original_string());
    //Temporary redirect 303
    redirect_to($solutionPath, 303);
    exit();
}



//Student filled path
$studentPath = $studentfolder . DIRECTORY_SEPARATOR . $url_base;
if (is_file($studentPath)) {
    //Static file, permanent redirect
    redirect_to($studentPath, 308);
}

$jsonPath = $studentPath . '.json';
if (!is_file($jsonPath)) {
    http_response_code(404);
    exit;
}

$parsedFile = ParsedFile::from_json(file_get_contents($jsonPath));
$filteredData = $parsedFile->filter_and_check_required_data($_POST);
$timestamp = (string) time();
$directory = dirname($studentPath);
$filename = basename($studentPath);
$timestampedFilename = $timestamp . '_' . $filename;
$timestampedPath = $directory . DIRECTORY_SEPARATOR . $timestampedFilename;


file_put_contents($timestampedPath, $parsedFile->filled_string($filteredData));
//Temporary redirect
redirect_to($timestampedPath, 303);
