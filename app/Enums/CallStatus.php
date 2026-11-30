<?php

namespace App\Enums;

enum CallStatus: string
{
    case Ringing = 'ringing';
    case Connected = 'connected';
    case Ended = 'ended';
    case Missed = 'missed';
    case Cancelled = 'cancelled';

    public function isActive(): bool
    {
        return in_array($this, [self::Ringing, self::Connected], true);
    }

    public function label(): string
    {
        return match ($this) {
            self::Ringing => 'Ringing',
            self::Connected => 'On the call',
            self::Ended => 'Finished',
            self::Missed => 'Not answered',
            self::Cancelled => 'Cancelled',
        };
    }

    public function badgeColor(): string
    {
        return match ($this) {
            self::Ringing => 'amber',
            self::Connected => 'green',
            self::Ended => 'zinc',
            self::Missed => 'red',
            self::Cancelled => 'zinc',
        };
    }
}
