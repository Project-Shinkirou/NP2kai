use std::{env, process::Command};

fn main() {
    println!("cargo:rerun-if-env-changed=SHINKI_COREKIT_ROOT");
    println!("cargo:rerun-if-env-changed=SHINKI_PYTHON");
    let status = Command::new(env::var_os("SHINKI_PYTHON").expect("use .shinki/core-ci.py"))
        .arg("shinki/native_build.py")
        .arg(env::var("TARGET").unwrap())
        .status()
        .expect("start native build");
    assert!(status.success(), "native producer failed: {status}");
}
