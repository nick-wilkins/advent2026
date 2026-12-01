<?php

namespace Tests\Feature;

use App\Enums\CallScript;
use App\Enums\CallStatus;
use App\Models\TerminalCall;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\File;
use Livewire\Livewire;
use Tests\TestCase;

class TerminalCallTest extends TestCase
{
    use RefreshDatabase;

    private string $audioFile;

    private bool $createdAudioFile = false;

    protected function setUp(): void
    {
        parent::setUp();

        $this->audioFile = public_path(CallScript::Day01Recruitment->audioPath());

        if (! File::exists($this->audioFile)) {
            File::put($this->audioFile, '');
            $this->createdAudioFile = true;
        }
    }

    protected function tearDown(): void
    {
        if ($this->createdAudioFile) {
            File::delete($this->audioFile);
        }

        parent::tearDown();
    }

    public function test_the_terminal_and_control_open_without_logging_in(): void
    {
        $this->get(route('terminal'))->assertOk();
        $this->get(route('control'))->assertOk()->assertSee('Recruitment');
    }

    public function test_a_call_rung_from_control_rings_answers_and_ends_on_the_terminal(): void
    {
        $terminal = Livewire::test('pages::terminal')->assertSet('status', 'idle');

        Livewire::test('pages::control')->call('ring', CallScript::Day01Recruitment->value);

        $terminal->call('sync')
            ->assertSet('status', 'ringing')
            ->assertSet('audioUrl', asset(CallScript::Day01Recruitment->audioPath()).'?v='.substr(md5_file($this->audioFile), 0, 8))
            ->assertSee('Professor Thistlewick')
            ->call('answer')
            ->assertSet('status', 'connected')
            ->call('hangUp')
            ->assertSet('status', 'idle');

        $call = TerminalCall::sole();
        $this->assertSame(CallStatus::Ended, $call->status);
        $this->assertNotNull($call->answered_at);
    }

    public function test_hanging_up_from_control_stops_the_terminal(): void
    {
        TerminalCall::factory()->connected()->create();
        $terminal = Livewire::test('pages::terminal')->assertSet('status', 'connected');

        Livewire::test('pages::control')->call('hangUp');

        $terminal->call('sync')->assertSet('status', 'idle');
        $this->assertSame(CallStatus::Cancelled, TerminalCall::sole()->status);
    }

    public function test_ringing_again_replaces_the_active_call(): void
    {
        $first = TerminalCall::factory()->create();

        Livewire::test('pages::control')->call('ring', CallScript::Day01Recruitment->value);

        $this->assertSame(CallStatus::Cancelled, $first->fresh()->status);
        $this->assertSame(1, TerminalCall::where('status', CallStatus::Ringing)->count());
    }

    public function test_a_call_without_audio_cannot_be_rung(): void
    {
        $audio = public_path(CallScript::Day24Keepers->audioPath());
        File::move($audio, "{$audio}.hidden");

        try {
            Livewire::test('pages::control')
                ->call('ring', CallScript::Day24Keepers->value)
                ->assertHasErrors('ring');
        } finally {
            File::move("{$audio}.hidden", $audio);
        }

        $this->assertSame(0, TerminalCall::count());
    }

    public function test_an_unanswered_call_stops_ringing_after_the_timeout(): void
    {
        TerminalCall::ring(CallScript::Day01Recruitment);

        $this->travel(TerminalCall::RING_TIMEOUT_SECONDS + 1)->seconds();

        Livewire::test('pages::terminal')->assertSet('status', 'idle');
        $this->assertSame(CallStatus::Missed, TerminalCall::sole()->status);
    }
}
