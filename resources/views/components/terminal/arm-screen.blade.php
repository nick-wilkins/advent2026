<div x-show="! armed" class="absolute inset-0 flex flex-col items-center justify-center gap-8 bg-[#0d0b08] p-8 text-center">
    <p class="font-['Cormorant_Garamond'] text-4xl font-semibold tracking-[0.2em] text-[#c9a24a] uppercase">Field Terminal</p>
    <p class="max-w-md text-lg text-[#efe6d2]/70">Turn the volume up, then tap below. The screen goes dark and waits for a call.</p>
    <button type="button" x-on:click="arm" class="rounded-full border border-[#c9a24a] px-10 py-4 text-xl tracking-widest text-[#c9a24a] uppercase">
        Arm terminal
    </button>
</div>
