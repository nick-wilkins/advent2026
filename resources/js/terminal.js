const ENDED_SCREEN_MS = 4000;

export default () => ({
    armed: false,
    phase: 'idle',
    elapsed: 0,
    audioContext: null,
    ringLoop: null,
    clock: null,
    callAudio: null,
    wakeLock: null,

    async arm() {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        this.audioContext = new AudioContext();
        await this.audioContext.resume();
        this.keepAudioAwake();

        this.callAudio = new Audio();
        this.callAudio.preload = 'auto';
        this.callAudio.addEventListener('ended', () => this.endCall());

        await this.requestWakeLock();
        document.addEventListener('visibilitychange', () => {
            if (document.visibilityState === 'visible') {
                this.requestWakeLock();
            }
        });

        const root = document.documentElement;
        (root.requestFullscreen || root.webkitRequestFullscreen)?.call(root)?.catch?.(() => {});

        this.armed = true;
        this.$wire.arm();
    },

    keepAudioAwake() {
        const silence = this.audioContext.createOscillator();
        const gain = this.audioContext.createGain();
        gain.gain.value = 0;
        silence.connect(gain).connect(this.audioContext.destination);
        silence.start();
    },

    async requestWakeLock() {
        try {
            this.wakeLock = await navigator.wakeLock?.request('screen');
        } catch (error) {
            this.wakeLock = null;
        }
    },

    react(status) {
        if (! this.armed) {
            return;
        }

        if (this.audioContext.state !== 'running') {
            this.audioContext.resume();
        }

        if (status === 'ringing') {
            if (this.phase === 'idle' || this.phase === 'ended') {
                this.phase = 'ringing';
                this.startRinging();
            }

            return;
        }

        this.stopRinging();

        if (status === 'idle' && this.phase === 'connected') {
            this.callAudio.pause();
            this.showEnded();

            return;
        }

        if (status === 'idle' && this.phase === 'ringing') {
            this.phase = 'idle';
        }

        if (status === 'connected' && this.phase !== 'connected') {
            this.$wire.hangUp();
        }
    },

    answer() {
        this.stopRinging();
        this.crackle();

        this.callAudio.src = this.$wire.audioUrl;
        this.callAudio.currentTime = 0;
        this.callAudio.play();

        this.phase = 'connected';
        this.elapsed = 0;
        clearInterval(this.clock);
        this.clock = setInterval(() => this.elapsed++, 1000);

        this.$wire.answer();
    },

    endCall() {
        this.showEnded();
        this.$wire.hangUp();
    },

    showEnded() {
        clearInterval(this.clock);
        this.phase = 'ended';
        setTimeout(() => {
            if (this.phase === 'ended') {
                this.phase = 'idle';
            }
        }, ENDED_SCREEN_MS);
    },

    get clockLabel() {
        const minutes = Math.floor(this.elapsed / 60);
        const seconds = String(this.elapsed % 60).padStart(2, '0');

        return `${minutes}:${seconds}`;
    },

    startRinging() {
        this.stopRinging();
        this.ringOnce();
        this.ringLoop = setInterval(() => this.ringOnce(), 3000);
    },

    stopRinging() {
        clearInterval(this.ringLoop);
        this.ringLoop = null;
    },

    ringOnce() {
        const start = this.audioContext.currentTime + 0.05;
        this.tone(start, 0.4);
        this.tone(start + 0.6, 0.4);
    },

    tone(start, duration) {
        const context = this.audioContext;
        const gain = context.createGain();
        gain.gain.setValueAtTime(0, start);
        gain.gain.linearRampToValueAtTime(0.25, start + 0.02);
        gain.gain.setValueAtTime(0.25, start + duration - 0.02);
        gain.gain.linearRampToValueAtTime(0, start + duration);
        gain.connect(context.destination);

        [400, 450].forEach((frequency) => {
            const oscillator = context.createOscillator();
            oscillator.frequency.value = frequency;
            oscillator.connect(gain);
            oscillator.start(start);
            oscillator.stop(start + duration);
        });
    },

    crackle() {
        const context = this.audioContext;
        const length = Math.floor(context.sampleRate * 0.5);
        const buffer = context.createBuffer(1, length, context.sampleRate);
        const samples = buffer.getChannelData(0);

        for (let i = 0; i < length; i++) {
            samples[i] = (Math.random() * 2 - 1) * (1 - i / length) * 0.3;
        }

        const source = context.createBufferSource();
        source.buffer = buffer;
        source.connect(context.destination);
        source.start();
    },
});
