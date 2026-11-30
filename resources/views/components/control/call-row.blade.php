@props(['script'])

<div {{ $attributes->class('flex items-center justify-between gap-4 py-3') }}>
    <div class="min-w-0">
        <flux:text size="sm">{{ __('Day :day', ['day' => $script->day()]) }} · {{ $script->caller()->displayName() }}</flux:text>
        <flux:heading class="truncate">{{ $script->title() }}</flux:heading>
        @unless ($script->hasAudio())
            <flux:badge size="sm" color="zinc">{{ __('No audio yet') }}</flux:badge>
        @endunless
    </div>
    <flux:button variant="primary" icon="phone-arrow-up-right" wire:click="ring('{{ $script->value }}')" :disabled="! $script->hasAudio()">
        {{ __('Ring') }}
    </flux:button>
</div>
