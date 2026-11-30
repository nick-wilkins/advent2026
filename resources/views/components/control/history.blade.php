@props(['calls'])

@if ($calls->isNotEmpty())
    <div class="flex flex-col gap-2">
        <flux:heading size="sm">{{ __('Recent calls') }}</flux:heading>
        @foreach ($calls as $call)
            <flux:text size="sm" wire:key="history-{{ $call->id }}">{{ $call->created_at->format('D j M, H:i') }} · {{ $call->script->title() }} · {{ $call->status->label() }}</flux:text>
        @endforeach
    </div>
@endif
