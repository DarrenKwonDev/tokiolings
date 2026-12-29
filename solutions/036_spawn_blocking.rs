// Reference solution for Exercise 036 - spawn_blocking
use std::thread::ThreadId;

pub fn fnv1a(data: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf29ce484222325;
    for byte in data {
        hash ^= u64::from(*byte);
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

pub async fn blocking_checksum(data: Vec<u8>) -> (u64, ThreadId, ThreadId) {
    let caller = std::thread::current().id();
    let (checksum, blocking_thread) = tokio::task::spawn_blocking(move || {
        let checksum = fnv1a(&data);
        (checksum, std::thread::current().id())
    })
    .await
    .expect("blocking checksum task panicked");
    (checksum, blocking_thread, caller)
}
