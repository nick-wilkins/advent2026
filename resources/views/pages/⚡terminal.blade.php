<?php

use App\Enums\CallStatus;
use App\Models\TerminalCall;
use Illuminate\Support\Facades\Cache;
use Livewire\Attributes\Computed;
use Livewire\Attributes\Layout;
use Livewire\Component;

new #[Layout('layouts::terminal')] class extends Component {
    public const string HEARTBEAT_KEY = 'meridian.terminal.heartbeat';

    public bool $armed = false;

    public ?int $callId = null;

    public string $status = 'idle';

    public ?string $audioUrl = null;

    public function mount(): void
    {
        $this->sync();
    }

    public function sync(): void
    {
        Cache::put(self::HEARTBEAT_KEY, ['seen_at' => now()->toIso8601String(), 'armed' => $this->armed], 120);

        $call = TerminalCall::current();

        $this->callId = $call?->id;
        $this->status = $call?->status->value ?? 'idle';
        $this->audioUrl = $call?->script->audioUrl();
        unset($this->call);
    }

    public function arm(): void
    {
        $this->armed = true;
        $this->sync();
    }

    public function answer(): void
    {
        $this->call?->answer();
        $this->sync();
    }

    public function hangUp(): void
    {
        $this->call?->finish();
        $this->sync();
    }

    #[Computed]
    public function call(): ?TerminalCall
    {
        return $this->callId ? TerminalCall::find($this->callId) : null;
    }
}; ?>

<div
    x-data="terminal"
    x-effect="react($wire.status)"
    wire:poll.2s.keep-alive="sync"
    class="relative h-full w-full font-['Special_Elite']"
>
    <x-terminal.arm-screen />

    <div x-show="armed && phase === 'idle'" class="absolute bottom-3 right-3 size-1 rounded-full bg-[#2a2418]"></div>

    @if ($this->call)
        <x-terminal.ringing-screen :script="$this->call->script" />
        <x-terminal.connected-screen :script="$this->call->script" />
    @endif

    <x-terminal.ended-screen />
</div>
