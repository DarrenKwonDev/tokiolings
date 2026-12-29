// Representative WRONG solution for Exercise 036 - spawn_blocking
// This file exists only for grader verification; it must fail the tests.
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
    // Wrong: does the work inline on the runtime worker and reports the caller as the blocking thread.
    let caller = std::thread::current().id();
    (fnv1a(&data), caller, caller)
}
