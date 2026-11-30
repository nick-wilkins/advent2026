<?php

use App\Enums\CallScript;
use App\Enums\CallStatus;
use App\Models\TerminalCall;
use Illuminate\Support\Carbon;
use Illuminate\Support\Collection;
use Illuminate\Support\Facades\Cache;
use Livewire\Attributes\Computed;
use Livewire\Attributes\Layout;
use Livewire\Attributes\Title;
use Livewire\Component;

new #[Layout('layouts::control'), Title('Call control')] class extends Component {
    public const int TERMINAL_ONLINE_SECONDS = 10;

    public function ring(string $script): void
    {
        $callScript = CallScript::from($script);

        if (! $callScript->hasAudio()) {
            $this->addError('ring', "No audio yet for “{$callScript->title()}”. Add {$callScript->audioPath()} and deploy.");

            return;
        }

        TerminalCall::ring($callScript);
    }

    public function hangUp(): void
    {
        $this->current?->finish(CallStatus::Cancelled);
        unset($this->current);
    }

    #[Computed]
    public function current(): ?TerminalCall
    {
        return TerminalCall::current();
    }

    /**
     * @return array{ready: bool, online: bool, heading: string, text: string}
     */
    #[Computed]
    public function terminal(): array
    {
        $heartbeat = Cache::get('meridian.terminal.heartbeat');
        $seenAt = $heartbeat ? Carbon::parse($heartbeat['seen_at']) : null;
        $online = $seenAt !== null && $seenAt->diffInSeconds(now()) <= self::TERMINAL_ONLINE_SECONDS;
        $armed = $online && $heartbeat['armed'];

        return [
            'ready' => $armed,
            'online' => $online,
            'heading' => match (true) {
                $armed => __('iPad ready'),
                $online => __('iPad online but not armed: tap “Arm terminal” on it'),
                default => __('iPad offline'),
            },
            'text' => $seenAt ? __('Last checked in :time', ['time' => $seenAt->diffForHumans()]) : __('Never checked in'),
        ];
    }

    /**
     * @return Collection<int, TerminalCall>
     */
    #[Computed]
    public function history(): Collection
    {
        return TerminalCall::query()->latest('id')->limit(6)->get();
    }
}; ?>

<div wire:poll.2s class="mx-auto flex w-full max-w-xl flex-col gap-6">
    <flux:heading size="xl">{{ __('Call control') }}</flux:heading>

    <x-control.terminal-status :terminal="$this->terminal" />

    @if ($this->current)
        <flux:card class="flex items-center justify-between gap-4">
            <div>
                <flux:heading>{{ $this->current->script->title() }}</flux:heading>
                <flux:badge size="sm" :color="$this->current->status->badgeColor()">{{ $this->current->status->label() }}</flux:badge>
            </div>
            <flux:button variant="danger" icon="phone-x-mark" wire:click="hangUp">{{ __('Hang up') }}</flux:button>
        </flux:card>
    @endif

    @error('ring')
        <flux:callout variant="danger" icon="exclamation-triangle" :heading="$message" />
    @enderror

    <div class="flex flex-col divide-y divide-zinc-200 dark:divide-zinc-700">
        @foreach (\App\Enums\CallScript::cases() as $script)
            <x-control.call-row :$script wire:key="{{ $script->value }}" />
        @endforeach
    </div>

    <x-control.history :calls="$this->history" />
</div>
