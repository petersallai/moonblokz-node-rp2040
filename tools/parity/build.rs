use std::env::var;

fn main() {
    println!("cargo:rerun-if-changed=memory.x");
    if var("CARGO_CFG_TARGET_OS").as_deref() == Ok("none") {
        println!(
            "cargo:rustc-link-search={}",
            var("CARGO_MANIFEST_DIR").unwrap()
        );
        println!("cargo:rustc-link-arg=-Tlink.x");
        println!("cargo:rustc-link-arg=--nmagic");
    }
}
