//! Exercise 039 - 'static bound
//!
//! 학습 목표
//! 빌린 &str을 tokio::spawn에 넘길 때 발생하는 'static 오류를 소유권 확보로 해결한다.
//!
//! 요구사항
//! 1. 컴파일 오류를 수정하시오.
//! 2. 함수가 반환된 뒤 원본 &str의 소유자가 drop되어도 태스크가 정상 완료되어야 하시오.
//! 3. 태스크는 호출 시점의 문자열 값을 그대로 반환해야 하시오.
//!
//! 제약 조건
//! - 함수 시그니처를 변경하지 마시오.

use tokio::task::JoinHandle;

pub fn spawn_owned(text: &str) -> JoinHandle<String> {
    tokio::spawn(async {
        text.to_owned()
    })
}
