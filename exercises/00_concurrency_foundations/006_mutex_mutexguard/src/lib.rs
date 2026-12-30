//! Exercise 006 - Mutex와 MutexGuard
//!
//! 학습 목표
//! Arc<Mutex<usize>>를 여러 스레드에서 공유해 경쟁 조건 없이 카운터를 증가시킨다.
//!
//! 요구사항
//! 1. Arc<Mutex<usize>> 카운터를 thread_count개의 스레드에서 증가시키시오.
//! 2. 총 증가 횟수는 정확히 increments가 되어야 하시오.
//! 3. thread_count가 0이면 0을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - 원자적 타입(AtomicUsize)을 사용하지 말고 Mutex로 구현하시오.

use std::{
    sync::{Arc, Mutex},
    thread,
};

pub fn concurrent_counter(increments: usize, threads: usize) -> usize {
    let shared = Arc::new(Mutex::new(0 as usize));
    let mut handles = Vec::with_capacity(threads);

    if threads == 0 {
        return 0;
    }

    let base = increments / threads;
    let remainder = increments % threads;

    for idx in 0..threads {
        let counter = shared.clone();
        let count = base + usize::from(idx < remainder);
        let handle = thread::spawn(move || {
            let mut guard = counter.lock().unwrap();
            *guard += count;
        });
        handles.push(handle);
    }

    handles.into_iter().for_each(|h| h.join().unwrap());

    let x = *shared.lock().unwrap();
    x
}
