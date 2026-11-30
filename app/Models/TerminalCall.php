<?php

namespace App\Models;

use App\Enums\CallScript;
use App\Enums\CallStatus;
use Database\Factories\TerminalCallFactory;
use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Support\Carbon;

/**
 * @property int $id
 * @property CallScript $script
 * @property CallStatus $status
 * @property ?Carbon $answered_at
 * @property ?Carbon $ended_at
 * @property Carbon $created_at
 */
class TerminalCall extends Model
{
    /** @use HasFactory<TerminalCallFactory> */
    use HasFactory;

    public const int RING_TIMEOUT_SECONDS = 90;

    public const int CALL_TIMEOUT_MINUTES = 15;

    protected $fillable = ['script', 'status', 'answered_at', 'ended_at'];

    protected function casts(): array
    {
        return [
            'script' => CallScript::class,
            'status' => CallStatus::class,
            'answered_at' => 'datetime',
            'ended_at' => 'datetime',
        ];
    }

    public static function ring(CallScript $script): self
    {
        self::current()?->finish(CallStatus::Cancelled);

        return self::create(['script' => $script, 'status' => CallStatus::Ringing]);
    }

    public static function current(): ?self
    {
        self::expireStale();

        return self::query()
            ->whereIn('status', [CallStatus::Ringing, CallStatus::Connected])
            ->latest('id')
            ->first();
    }

    public static function expireStale(): void
    {
        self::query()
            ->where('status', CallStatus::Ringing)
            ->where('created_at', '<', now()->subSeconds(self::RING_TIMEOUT_SECONDS))
            ->update(['status' => CallStatus::Missed, 'ended_at' => now()]);

        self::query()
            ->where('status', CallStatus::Connected)
            ->where('answered_at', '<', now()->subMinutes(self::CALL_TIMEOUT_MINUTES))
            ->update(['status' => CallStatus::Ended, 'ended_at' => now()]);
    }

    public function answer(): void
    {
        if ($this->status !== CallStatus::Ringing) {
            return;
        }

        $this->update(['status' => CallStatus::Connected, 'answered_at' => now()]);
    }

    public function finish(CallStatus $status = CallStatus::Ended): void
    {
        if (! $this->status->isActive()) {
            return;
        }

        $this->update(['status' => $status, 'ended_at' => now()]);
    }
}
