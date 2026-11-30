<div x-show="phase === 'ended'" x-transition.opacity.duration.700ms class="absolute inset-0 flex flex-col items-center justify-center gap-4 bg-black text-center">
    <p class="text-2xl tracking-[0.3em] text-[#c9a24a] uppercase">Transmission ended</p>
    <p class="text-[#efe6d2]/50" x-text="clockLabel"></p>
</div>
