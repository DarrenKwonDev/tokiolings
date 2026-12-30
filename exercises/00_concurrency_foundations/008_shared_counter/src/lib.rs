//! Exercise 008 - Shared Counter 종합 실습
//!
//! 학습 목표
//! Arc<Mutex<usize>>를 캡슐화한 SharedCounter를 만들고, 여러 스레드에서 안전하게 사용한다.
//!
//! 요구사항
//! 1. SharedCounter::new는 0으로 초기화된 카운터를 만드시오.
//! 2. increment(&self, amount)는 공유 카운터를 amount만큼 증가시키시오.
//! 3. value(&self)는 현재 값을 반환하시오.
//! 4. Clone된 핸들은 같은 카운터를 공유해야 하시오.
//! 5. count_with_threads(threads, per_thread)는 모든 스레드가 끝난 뒤 총합을 반환하시오.
//!
//! 제약 조건
//! - 구조체의 공개 API(이름, 시그니처)를 변경하지 마시오.
//! - Clone이 깊은 복사가 아니라 공유 핸들이 되도록 하시오.

use std::{
    sync::{Arc, Mutex},
    thread,
};

#[derive(Clone, Default)]
pub struct SharedCounter {
    inner: Arc<Mutex<usize>>,
}

impl SharedCounter {
    pub fn new() -> Self {
        Self {
            inner: Arc::new(Mutex::new(0)),
        }
    }

    pub fn increment(&self, amount: usize) {
        let mut g = self.inner.lock().unwrap();
        *g += amount;
    }

    pub fn value(&self) -> usize {
        let x = self.inner.lock().unwrap();
        *x
    }
}

pub fn count_with_threads(threads: usize, per_thread: usize) -> usize {
    let counter = SharedCounter::new();
    let mut handles = Vec::with_capacity(threads);

    for _ in 0..threads {
        let cloned = counter.clone();
        let hw = thread::spawn(move || {
            cloned.increment(per_thread);
        });
        handles.push(hw);
    }

    handles.into_iter().for_each(|hw| hw.join().unwrap());

    counter.value()
}
