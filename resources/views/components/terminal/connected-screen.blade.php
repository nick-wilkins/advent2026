@props(['script'])

<div x-show="phase === 'connected'" x-transition.opacity class="absolute inset-0 flex flex-col items-center justify-center gap-10 bg-[#0b0906] px-8 text-center">
    <x-terminal.caller :$script class="size-44" />

    <div class="space-y-2">
        <p class="font-['Cormorant_Garamond'] text-4xl font-semibold">{{ $script->caller()->displayName() }}</p>
        <p class="text-lg text-[#efe6d2]/60">{{ $script->location() }}</p>
    </div>

    <div class="flex h-16 items-center gap-1.5" aria-hidden="true">
        @foreach (range(1, 18) as $bar)
            <span class="w-2 animate-pulse rounded-full bg-[#c9a24a]" style="height: {{ 20 + ($bar * 37) % 80 }}%; animation-delay: {{ ($bar * 130) % 900 }}ms"></span>
        @endforeach
    </div>

    <div class="space-y-1">
        <p class="text-3xl tabular-nums" x-text="clockLabel"></p>
        <p class="text-sm tracking-[0.3em] text-green-500 uppercase">Secure line</p>
    </div>
</div>
