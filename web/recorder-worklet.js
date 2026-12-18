class Recorder extends AudioWorkletProcessor {
    constructor () {
        super();
        this.size = 4096;
        this.buffer = new Float32Array(this.size);
        this.count = 0;
    }

    process (inputs) {
        const channel = inputs[0][0];
        if (channel) {
            for (let i = 0; i < channel.length; i++) {
                this.buffer[this.count++] = channel[i];
                if (this.count === this.size) {
                    this.port.postMessage(this.buffer, [this.buffer.buffer]);
                    this.buffer = new Float32Array(this.size);
                    this.count = 0;
                }
            }
        }
        return true;
    }
}

registerProcessor("recorder", Recorder);
