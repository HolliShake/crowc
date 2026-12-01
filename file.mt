import "core:io";

struct Dog {
    name: str;
    age:i32;
    fn construct(): void {
        self.age = 1;
    }

    fn bark(a:i32):i32 {
        return 1;
    }
}

union Value {
    intt: i32;
    d: Dog;
}

var x:i32 = 127;

var dd: Dog = Dog {
    age = 1 + add(1,3)
};

var v:*Value = new Value { intt = 1000 };

fn add(a: i32, b:i32): i32 {
    a + b;
    100 / 10;
    let d: Dog = Dog {
        age = 2 + 2
    };
    d.free();
    return a + b;
}

x = add(1, 2);

var myArr: [100]i32 = [2,3,4,5,6];

fn returnArray(): [10]i32 {
    return [1,2,3];
} 

import "./tests/import_helper" as helper;

fn main(): i32 {
    io.println("Hello World!");
    ++x;
    add(1, 2);
    let x: [10]i32 = [1,2,3];
    returnArray()[1];
    helper.value();
    helper.value;
    const vars:i32 = 100;
    return 1;
}
