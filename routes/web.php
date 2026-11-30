<?php

use Illuminate\Support\Facades\Route;

Route::view('/', 'welcome')->name('home');

Route::middleware(['auth', 'verified'])->group(function () {
    Route::view('dashboard', 'dashboard')->name('dashboard');
});

Route::middleware(['auth'])->group(function () {
    Route::livewire('terminal', 'pages::terminal')->name('terminal');
    Route::livewire('control', 'pages::control')->name('control');
});

require __DIR__.'/settings.php';
