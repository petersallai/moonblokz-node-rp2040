//! Links `memory.x`, and adapts the storage stub to the trait of the
//! workspace being measured (`FOOTPRINT_WS`): `read_block_into` (DEC-136)
//! or the older by-value `read_block`, and the slot flag of `save_block` /
//! `read_block_into` (DEC-426) or the older flagless pair, and the slot mark
//! (DEC-581) where the trait has it. The roots of the calls that Epic 10
//! completed are built only where the blockchain has them (`query_calls`).
fn main() {
    let out = std::path::PathBuf::from(std::env::var_os("OUT_DIR").unwrap());
    std::fs::write(out.join("memory.x"), include_bytes!("memory.x")).unwrap();
    println!("cargo:rustc-link-search={}", out.display());
    println!("cargo:rerun-if-changed=memory.x");
    println!("cargo::rustc-check-cfg=cfg(storage_read_into)");
    println!("cargo::rustc-check-cfg=cfg(storage_slot_flag)");
    println!("cargo::rustc-check-cfg=cfg(storage_slot_mark)");
    println!("cargo::rustc-check-cfg=cfg(query_calls)");
    println!("cargo:rerun-if-env-changed=FOOTPRINT_WS");
    // `footprint.py` measures the blockchain's static RAM per node by building the
    // probe at other node counts than the scheme's profile.
    println!("cargo:rerun-if-env-changed=FOOTPRINT_MAX_NODES");
    let max_nodes = match std::env::var("FOOTPRINT_MAX_NODES") {
        Ok(n) => format!("Some({}usize)", n.parse::<usize>().expect("FOOTPRINT_MAX_NODES")),
        Err(_) => "None".to_string(),
    };
    std::fs::write(out.join("max_nodes.rs"), max_nodes).unwrap();
    let ws = std::env::var("FOOTPRINT_WS").expect("FOOTPRINT_WS");
    let lib = std::fs::read_to_string(format!("{ws}/moonblokz-storage/src/lib.rs")).unwrap();
    if lib.contains("fn read_block_into(") {
        println!("cargo:rustc-cfg=storage_read_into");
    }
    if lib.contains("-> Result<bool, StorageError>;") {
        println!("cargo:rustc-cfg=storage_slot_flag");
    }
    if lib.contains("fn mark_block(") {
        println!("cargo:rustc-cfg=storage_slot_mark");
    }
    // The replenishment responder (Story 10.4) came after the changed query signatures.
    if std::path::Path::new(&format!("{ws}/moonblokz-blockchain/src/api/exchange.rs")).exists() {
        println!("cargo:rustc-cfg=query_calls");
    }
}
