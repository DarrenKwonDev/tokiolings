//! Exercise 036 - spawn_blocking
//!
//! 학습 목표
//! CPU를 오래 쓰는 체크섬 계산을 spawn_blocking으로 전용 블로킹 스레드에 위임하고 스레드 ID를 관찰한다.
//!
//! 요구사항
//! 1. fnv1a(&data) 계산을 spawn_blocking 클로저 안에서 수행하시오.
//! 2. blocking 스레드 안에서 계산한 체크섬과 그 스레드의 ThreadId, 호출자 ThreadId를 (checksum, blocking_thread, caller_thread)로 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 fnv1a 함수를 변경하지 마시오.
//! - 계산을 async 태스크 안에서 직접 수행하지 마시오.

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
    todo!()
}
