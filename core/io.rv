

include "<stdio.h>" {
    // usable inside this file, only, cannot mark as public for import 
    fn printf(__fmt: const str, ...): i32;
}


pub fn print(s: str): void {
    printf("%s", s);
}

pub fn println(s: str): void {
    printf("%s\n", s);
}

