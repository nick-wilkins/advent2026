<?php

namespace App\Enums;

enum CallScript: string
{
    case Day01Recruitment = 'day-01-recruitment';
    case Day02FieldKit = 'day-02-field-kit';
    case Day03Parcel = 'day-03-parcel';
    case Day04Lenses = 'day-04-lenses';
    case Day05EvidenceBox = 'day-05-evidence-box';
    case Day06FirstDoor = 'day-06-first-door';
    case Day07Prague = 'day-07-prague';
    case Day08WhatWeKnow = 'day-08-what-we-know';
    case Day09LampInk = 'day-09-lamp-ink';
    case Day10MyMortar = 'day-10-my-mortar';
    case Day11DeadSea = 'day-11-dead-sea';
    case Day12Jaipur = 'day-12-jaipur';
    case Day13Cambodia = 'day-13-cambodia';
    case Day14China = 'day-14-china';
    case Day15Mexico = 'day-15-mexico';
    case Day16SouthAmerica = 'day-16-south-america';
    case Day17Parcel = 'day-17-parcel';
    case Day17Tonight = 'day-17-tonight';
    case Day18Rowan = 'day-18-rowan';
    case Day19Italy = 'day-19-italy';
    case Day20Engine = 'day-20-engine';
    case Day21Britain = 'day-21-britain';
    case Day22ThreeHours = 'day-22-three-hours';
    case Day23Journey = 'day-23-journey';
    case Day24Briefing = 'day-24-briefing';
    case Day24Keepers = 'day-24-keepers';

    public function day(): int
    {
        return (int) substr($this->value, 4, 2);
    }

    public function title(): string
    {
        return match ($this) {
            self::Day01Recruitment => 'Recruitment',
            self::Day02FieldKit => 'The Field Kit',
            self::Day03Parcel => 'About that parcel',
            self::Day04Lenses => 'My old lenses',
            self::Day05EvidenceBox => 'The evidence box',
            self::Day06FirstDoor => 'The thief wants to be followed',
            self::Day07Prague => 'Arrived in Prague',
            self::Day08WhatWeKnow => 'What we know',
            self::Day09LampInk => 'Lamp-ink',
            self::Day10MyMortar => 'My mortar!',
            self::Day11DeadSea => 'Where nobody sinks',
            self::Day12Jaipur => 'Jaipur, 1984',
            self::Day13Cambodia => 'A bet about a crocodile',
            self::Day14China => 'The Court Figures',
            self::Day15Mexico => 'Across the Pacific',
            self::Day16SouthAmerica => 'Bright feathers',
            self::Day17Parcel => 'The story so far',
            self::Day17Tonight => 'Tonight. Together.',
            self::Day18Rowan => 'R.A. speaks',
            self::Day19Italy => 'Not where you think',
            self::Day20Engine => 'The Engine runs',
            self::Day21Britain => 'Turn again',
            self::Day22ThreeHours => 'We talked for three hours',
            self::Day23Journey => 'Safe travels',
            self::Day24Briefing => 'Final briefing',
            self::Day24Keepers => 'The Keepers',
        };
    }

    public function caller(): Caller
    {
        return match ($this) {
            self::Day18Rowan => Caller::Rowan,
            self::Day24Keepers => Caller::Both,
            default => Caller::Professor,
        };
    }

    public function location(): string
    {
        return match ($this) {
            self::Day01Recruitment, self::Day06FirstDoor => 'Location withheld',
            self::Day02FieldKit => 'The study',
            self::Day03Parcel => 'A railway platform, somewhere',
            self::Day04Lenses => 'A train, somewhere north',
            self::Day05EvidenceBox => 'A cafe, somewhere',
            self::Day07Prague => 'Prague, Czech Republic',
            self::Day08WhatWeKnow => 'A ferry, Istanbul',
            self::Day09LampInk => 'The desert, Arabia',
            self::Day10MyMortar => 'East Africa',
            self::Day11DeadSea => 'The Dead Sea',
            self::Day12Jaipur => 'Jaipur, India',
            self::Day13Cambodia => 'Angkor Wat, Cambodia',
            self::Day14China => 'China',
            self::Day15Mexico => 'Mexico',
            self::Day16SouthAmerica => 'The mountains of Chile',
            self::Day17Parcel => 'An aeroplane, flying north',
            self::Day17Tonight => 'An aeroplane, nearly in Canada',
            self::Day19Italy => 'Rome, Italy',
            self::Day21Britain => 'Highgate Hill, London',
            self::Day18Rowan => 'Location unknown',
            self::Day20Engine, self::Day22ThreeHours, self::Day24Briefing => 'The study',
            self::Day23Journey => 'Somewhere over the Channel',
            self::Day24Keepers => 'Two lines, one call',
        };
    }

    public function audioPath(): string
    {
        return "audio/calls/{$this->value}.mp3";
    }

    public function hasAudio(): bool
    {
        return file_exists(public_path($this->audioPath()));
    }

    public function audioUrl(): string
    {
        return asset($this->audioPath()).'?v='.substr(md5_file(public_path($this->audioPath())) ?: '', 0, 8);
    }
}
