struct Sample {
    value: i32;
}

fn identity(value: i32): i32 {
    return value;
}

fn main(): void {
    let value: i32 = (1 + 2) * 3 / 2 % 4;
    value += 1;
    value -= 1;
    value *= 2;
    value /= 2;
    value %= 5;

    let shifted: i32 = value << 1 >> 1;
    let bitwise: i32 = (value & 3) | (shifted ^ 1);
    value <<= 1;
    value >>= 1;
    value &= 7;
    value |= 1;
    value ^= 1;

    let comparison: bool = value < shifted && value <= shifted
        || value > 0 && value >= 0;
    let equality: bool = value == shifted || value != 0;
    let negated: bool = !false;
    let signed_value: i32 = +value - -1;
    value++;

    let sample: Sample = Sample { value = identity(value) };
    sample.value++;
    let values: [3]i32 = [value, shifted, sample.value];
    let indexed: i32 = values[0];
    let text: str = "smoke";
    let character: char = 's';
    let decimal: f64 = 1.5;
    let flag: bool = true;
    let null_pointer: *i32 = null;
}