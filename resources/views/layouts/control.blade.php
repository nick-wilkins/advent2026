<!DOCTYPE html>
<html lang="en-GB" class="dark">
    <head>
        @include('partials.head')
    </head>
    <body class="min-h-screen bg-white antialiased dark:bg-zinc-800">
        <flux:main>
            {{ $slot }}
        </flux:main>

        @fluxScripts
    </body>
</html>
