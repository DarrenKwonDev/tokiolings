//! Exercise 004 - Scoped Threads
//!
//! 학습 목표
//! thread::scope로 지역 데이터를 빌리는 스레드를 만들고, 두 조각의 합을 구한다.
//!
//! 요구사항
//! 1. thread::scope를 사용해 values 슬라이스를 두 부분으로 나누어 병렬로 합을 구하시오.
//! 2. 두 부분합을 더해 반환하시오.
//! 3. 빈 슬라이스는 0을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 입력 슬라이스를 복제하거나 소유권을 가져가지 마시오.

use std::thread::{self, ScopedJoinHandle};

pub fn scoped_sum(values: &[i64]) -> i64 {
    let handle: ScopedJoinHandle<i64> = thread::scope(|s| {
        let (l, r) = values.split_at(values.len() / 2);
        let h1 = s.spawn(|| l.iter().sum());
        let h2 = s.spawn(|| r.iter().sum());
        h1.join().unwrap() + h2.join().unwrap()
    });

    handle.join().unwrap()
}
