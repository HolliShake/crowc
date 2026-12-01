import "../core/io" as io;

struct StressBuilder {
    value: i32;

    fn construct(): void {
        self.value = 0;
    }

    pub fn append(value: i32): void {
        self.value += value;
    }
}

fn main(): i32 {
    let builder: StressBuilder = StressBuilder { value = 0 };
    let heap: *StressBuilder = new StressBuilder { value = 0 };
    let outer: i32 = 0;
    let inner: i32 = 0;
    let total: i32 = 0;

    while (outer < 100) {
        inner = 0;
        while (inner < 100) {
            switch (inner % 10) {
                case 0:
                    builder.append(1);
                    heap.append(1);
                    total++;
                    inner++;
                    continue;
                case 1, 2, 3:
                    break;
                default:
                    inner++;
                    continue;
            }
            inner++;
        }
        outer++;
    }

    if (builder.value != 1000) {
        return 1;
    }
    if (heap.value != 1000) {
        return 2;
    }
    if (total != 1000) {
        return 3;
    }
    io.println("stress complete");
    heap.free();
    return 0;
}
