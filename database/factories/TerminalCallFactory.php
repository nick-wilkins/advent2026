<?php

namespace Database\Factories;

use App\Enums\CallScript;
use App\Enums\CallStatus;
use App\Models\TerminalCall;
use Illuminate\Database\Eloquent\Factories\Factory;

/**
 * @extends Factory<TerminalCall>
 */
class TerminalCallFactory extends Factory
{
    public function definition(): array
    {
        return [
            'script' => CallScript::Day01Recruitment,
            'status' => CallStatus::Ringing,
        ];
    }

    public function connected(): static
    {
        return $this->state(['status' => CallStatus::Connected, 'answered_at' => now()]);
    }
}
