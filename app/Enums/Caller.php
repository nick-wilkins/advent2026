<?php

namespace App\Enums;

enum Caller: string
{
    case Professor = 'professor';
    case Rowan = 'rowan';
    case Both = 'both';

    public function displayName(): string
    {
        return match ($this) {
            self::Professor => 'Professor Thistlewick',
            self::Rowan => 'R. Ashwood',
            self::Both => 'Thistlewick & Ashwood',
        };
    }

    public function initials(): string
    {
        return match ($this) {
            self::Professor => 'T',
            self::Rowan => 'R.A.',
            self::Both => 'T & R.A.',
        };
    }

    public function portraitUrl(): ?string
    {
        $path = "images/callers/{$this->value}.jpg";

        if (! file_exists(public_path($path))) {
            return null;
        }

        return asset($path).'?v='.substr(md5_file(public_path($path)) ?: '', 0, 8);
    }
}
