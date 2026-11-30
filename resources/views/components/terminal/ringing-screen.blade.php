@props(['script'])

<div x-show="phase === 'ringing'" x-transition.opacity class="absolute inset-0 flex flex-col items-center justify-between bg-radial from-[#2a2015] to-[#0b0906] px-8 py-16 text-center">
    <div class="space-y-3">
        <p class="text-sm tracking-[0.4em] text-[#c9a24a]/80 uppercase">The Order of the Lost Meridian</p>
        <p class="animate-pulse text-xl tracking-[0.3em] text-[#efe6d2] uppercase">Incoming transmission</p>
    </div>

    <div class="flex flex-col items-center gap-8">
        <div class="relative">
            <span class="absolute inset-0 animate-ping rounded-full border-2 border-[#c9a24a]/50"></span>
            <x-terminal.caller :$script class="size-56" />
        </div>
        <div class="space-y-2">
            <p class="font-['Cormorant_Garamond'] text-5xl font-semibold">{{ $script->caller()->displayName() }}</p>
            <p class="text-lg text-[#efe6d2]/60">{{ $script->location() }}</p>
        </div>
    </div>

    <button type="button" x-on:click="answer" class="flex flex-col items-center gap-3">
        <span class="flex size-28 animate-bounce items-center justify-center rounded-full bg-green-600 shadow-[0_0_40px_rgba(22,163,74,0.6)]">
            <flux:icon.phone variant="solid" class="size-12 text-white" />
        </span>
        <span class="text-xl tracking-[0.3em] uppercase">Answer</span>
    </button>
</div>
