use std::{env, process::Command};

fn main() {
    println!("cargo:rerun-if-env-changed=SHINKI_COREKIT_ROOT");
    println!("cargo:rerun-if-env-changed=SHINKI_PYTHON");
    let target = env::var("TARGET").unwrap();
    let recipe = if target == "wasm32-unknown-emscripten" {
        "shinki/web_build.py"
    } else {
        "shinki/native_build.py"
    };
    println!("cargo:rerun-if-env-changed=SHINKI_RELEASE_TAG");
    let status = Command::new(env::var_os("SHINKI_PYTHON").expect("use .shinki/core-ci.py"))
        .arg(recipe)
        .arg(target)
        .status()
        .expect("start native build");
    assert!(status.success(), "native producer failed: {status}");
}
