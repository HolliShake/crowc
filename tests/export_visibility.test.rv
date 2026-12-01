import "./export_visibility_helper" as exports;

fn main(): i32 {
    let point: exports.Point = exports.Point { x = 7 };
    let value: exports.Value = exports.Value { integer = 9 };

    if (point.x != 7) {
        return 1;
    }
    if (value.integer != 9) {
        return 2;
    }
    if (point.get() != 7) {
        return 3;
    }
    if (exports.mutable != 40) {
        return 4;
    }
    if (exports.constant != 2) {
        return 5;
    }
    return 0;
}
