//! Exercise 001 - std::thread::spawn
//!
//! 학습 목표
//! std::thread::spawn으로 체크섬 계산을 새 OS Thread에 맡기고, join으로 결과를 받아온다.
//!
//! 요구사항
//! 1. checksum_on_thread에서 data를 소유한 클로저를 thread::spawn으로 실행하시오.
//! 2. 새 스레드 안에서 checksum(&data)를 계산해 반환하시오.
//! 3. join으로 워커 결과를 받아 반환하시오. 호출한 스레드에서 checksum을 직접 호출하지 마시오.
//!
//! 제약 조건
//! - 함수 시그니처와 checksum 함수를 변경하지 마시오.
//! - 호출한 스레드에서 checksum을 직접 호출하지 마시오.

use std::thread;

fn checksum(data: &[u8]) -> u64 {
    data.iter()
        .fold(0u64, |acc, &byte| acc.wrapping_mul(31).wrapping_add(u64::from(byte)))
}

pub fn checksum_on_thread(data: Vec<u8>) -> u64 {
    todo!()
}
