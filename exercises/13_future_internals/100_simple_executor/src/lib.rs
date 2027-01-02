//! Exercise 100 - 간단한 Executor
//!
//! 학습 목표
//! std::thread::park/unpark와 Wake 기반 Waker로 Future를 완료까지 구동하는 안전한 block_on executor를 구현한다.
//!
//! 요구사항
//! 1. block_on_simple<F: Future>(future: F) -> F::Output을 구현하시오.
//! 2. ThreadWaker가 wake 시 AtomicBool을 true로 만들고 thread.unpark()를 호출하게 하시오.
//! 3. poll이 Pending이면 플래그가 false인 동안 thread::park()로 대기하되, wake가 이미 왔으면 park하지 않으시오.
//! 4. Ready(value)이면 값을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - unsafe를 사용하지 마시오.
//! - 바쁜 루프(busy loop)로 Pending을 폴링하지 마시오.

use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll, Wake, Waker};
use std::thread::{self, Thread};
use std::future::Future;

pub fn block_on_simple<F: Future>(future: F) -> F::Output {
    todo!()
}

// ---- 아래는 문제 풀이를 돕기 위해 미리 채워 둔 보조 코드입니다 ----
struct ThreadWaker {
    thread: Thread,
    notified: AtomicBool,
}

impl ThreadWaker {
    fn notify(&self) {
        self.notified.store(true, Ordering::SeqCst);
        self.thread.unpark();
    }
}

impl Wake for ThreadWaker {
    fn wake(self: Arc<Self>) {
        self.notify();
    }

    fn wake_by_ref(self: &Arc<Self>) {
        self.notify();
    }
}
