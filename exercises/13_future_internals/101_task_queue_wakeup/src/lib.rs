//! Exercise 101 - Task Queue 및 Wake-up 실험
//!
//! 학습 목표
//! Waker가 호출된 태스크만 실행 큐에 넣는 wake 기반 task queue executor를 구현하고, busy polling과 poll 횟수로 구분한다.
//!
//! 요구사항
//! 1. run_tasks(futures)는 입력 순서대로 결과 Vec<u32>를 반환하시오.
//! 2. 각 태스크 id마다 TaskWaker를 만들고, wake 시 scheduled가 false일 때만 큐에 id를 push하시오.
//! 3. executor는 큐에서 id를 꺼낼 때 scheduled[id]를 false로 만들고 Future를 poll하시오.
//! 4. Ready면 results[id]에 저장하고, Pending이면 Future를 다시 저장하되 직접 큐에 넣지 마시오.
//! 5. 큐가 비면 종료하고 모든 태스크의 결과를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - unsafe를 사용하지 마시오.
//! - Pending일 때 무조건 재큐잉하지 마시오.

use std::collections::VecDeque;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, Wake, Waker};
use std::future::Future;
use std::pin::Pin;

pub fn run_tasks(futures: Vec<Pin<Box<dyn Future<Output = u32>>>>) -> Vec<u32> {
    let _ = futures;
    todo!()
}

// ---- 아래는 문제 풀이를 돕기 위해 미리 채워 둔 보조 코드입니다 ----
struct Scheduler {
    queue: Mutex<VecDeque<usize>>,
    scheduled: Vec<AtomicBool>,
}

struct TaskWaker {
    id: usize,
    scheduler: Arc<Scheduler>,
}

impl TaskWaker {
    fn schedule(&self) {
        // Only enqueue once per wake-up. Spell out the shared `scheduled` flag.
        if !self.scheduler.scheduled[self.id].swap(true, Ordering::SeqCst) {
            self.scheduler
                .queue
                .lock()
                .expect("scheduler queue poisoned")
                .push_back(self.id);
        }
    }
}

impl Wake for TaskWaker {
    fn wake(self: Arc<Self>) {
        self.schedule();
    }

    fn wake_by_ref(self: &Arc<Self>) {
        self.schedule();
    }
}
