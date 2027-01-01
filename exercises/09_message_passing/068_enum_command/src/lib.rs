//! Exercise 068 - enum 기반 Command
//!
//! 학습 목표
//! enum Command로 Set/Get/Delete를 정의하고, mpsc Receiver를 소유한 태스크가 HashMap을 조작하게 한다.
//!
//! 요구사항
//! 1. run_store는 rx.recv().await로 Command를 하나씩 처리하시오.
//! 2. Set { key, value }는 저장/덮어쓰기, Get { key, reply }는 현재 값(Option<i32>)을 reply로 전송, Delete { key }는 키를 제거하시오.
//! 3. Receiver가 None을 반환하면 현재 HashMap을 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 Command enum을 변경하지 마시오.

use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

#[derive(Debug)]
pub enum Command {
    Set { key: String, value: i32 },
    Get { key: String, reply: oneshot::Sender<Option<i32>> },
    Delete { key: String },
}

pub async fn run_store(
    mut rx: mpsc::Receiver<Command>,
    mut store: HashMap<String, i32>,
) -> HashMap<String, i32> {
    todo!()
}
