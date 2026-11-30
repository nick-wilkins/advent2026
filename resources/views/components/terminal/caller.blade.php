@props(['script'])

<div {{ $attributes->class('relative flex items-center justify-center rounded-full border-2 border-[#c9a24a] bg-[#1a150e] overflow-hidden') }}>
    @if ($script->caller()->portraitUrl())
        <img src="{{ $script->caller()->portraitUrl() }}" alt="" class="size-full object-cover sepia-[.25]" />
    @else
        <span class="font-['Cormorant_Garamond'] text-6xl font-bold text-[#c9a24a]">{{ $script->caller()->initials() }}</span>
    @endif
</div>
