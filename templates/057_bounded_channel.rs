//! Exercise 057 - Bounded Channel
//!
//! 학습 목표
//! bounded channel의 capacity만큼만 try_send가 성공하고 그 다음은 Full이 된다는 것을 관찰한다.
//!
//! 요구사항
//! 1. capacity가 0이면 1로 간주하시오.
//! 2. 채널을 만들고 아무도 소비하지 않은 상태에서 attempts번 try_send를 시도해 성공 개수를 세시오.
//! 3. Full을 만나면 즉시 중단하시오.
//! 4. 마지막에 버퍼에서 꺼낸 값의 개수를 세시오.
//! 5. (성공한 send 수, 꺼낸 값 수)를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.
//! - unbounded_channel을 사용하지 마시오.

use tokio::sync::mpsc;

pub async fn fill_until_full(capacity: usize, attempts: usize) -> (usize, usize) {
    todo!()
}
