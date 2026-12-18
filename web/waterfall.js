const MAX_FREQ = 10000;
const STOPS = [
    [0.00, [10, 20, 29]],
    [0.35, [16, 48, 60]],
    [0.60, [30, 143, 136]],
    [0.82, [60, 199, 189]],
    [1.00, [242, 165, 65]],
];

function colour (v) {
    for (let i = 1; i < STOPS.length; i++) {
        if (v <= STOPS[i][0]) {
            const [p0, c0] = STOPS[i - 1];
            const [p1, c1] = STOPS[i];
            const t = (v - p0) / (p1 - p0);
            return [0, 1, 2].map((j) => Math.round(c0[j] + t * (c1[j] - c0[j])));
        }
    }
    return STOPS[STOPS.length - 1][1];
}

const TABLE = Array.from({ length: 256 }, (_, i) => colour(i / 255));

export class Waterfall {
    constructor (canvas) {
        this.canvas = canvas;
        this.g = canvas.getContext("2d");
        this.analyser = null;
        this.users = 0;
        this.frame = null;
        this.resize();
        window.addEventListener("resize", () => this.resize());
    }

    resize () {
        const dpr = window.devicePixelRatio || 1;
        const w = Math.round(this.canvas.clientWidth * dpr);
        const h = Math.round(this.canvas.clientHeight * dpr);
        if (w === this.canvas.width && h === this.canvas.height) return;
        this.canvas.width = w;
        this.canvas.height = h;
        this.g.fillStyle = "rgb(10, 20, 29)";
        this.g.fillRect(0, 0, w, h);
        this.step = Math.max(1, Math.round(2 * dpr));
        this.column = this.g.createImageData(this.step, h);
    }

    connect (ctx, node) {
        if (!this.analyser) {
            this.analyser = ctx.createAnalyser();
            this.analyser.fftSize = 2048;
            this.analyser.minDecibels = -88;
            this.analyser.maxDecibels = -35;
            this.analyser.smoothingTimeConstant = 0;
            this.data = new Uint8Array(this.analyser.frequencyBinCount);
            this.rate = ctx.sampleRate;
        }
        node.connect(this.analyser);
    }

    start () {
        this.users++;
        if (!this.frame) this.frame = requestAnimationFrame(() => this.draw());
    }

    stop () {
        this.users = Math.max(0, this.users - 1);
    }

    draw () {
        if (this.users === 0) {
            this.frame = null;
            return;
        }
        const { width: w, height: h } = this.canvas;
        this.analyser.getByteFrequencyData(this.data);
        this.g.drawImage(this.canvas, -this.step, 0);

        const binHz = this.rate / this.analyser.fftSize;
        const px = this.column.data;
        for (let y = 0; y < h; y++) {
            const freq = (1 - y / h) * MAX_FREQ;
            const value = this.data[Math.min(this.data.length - 1, Math.round(freq / binHz))];
            const [r, g, b] = TABLE[value];
            for (let x = 0; x < this.step; x++) {
                const i = (y * this.step + x) * 4;
                px[i] = r; px[i + 1] = g; px[i + 2] = b; px[i + 3] = 255;
            }
        }
        this.g.putImageData(this.column, w - this.step, 0);
        this.frame = requestAnimationFrame(() => this.draw());
    }
}
