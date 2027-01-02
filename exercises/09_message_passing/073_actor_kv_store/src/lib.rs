//! Exercise 073 - Actor-style Key-Value Store
//!
//! 학습 목표
//! ActorHandle과 내부 actor 태스크를 구현해 mpsc 명령 + oneshot 응답으로 KV 저장소를 캡슐화한다.
//!
//! 요구사항
//! 1. ActorHandle::spawn은 capacity 16인 명령 채널과 actor 태스크(run_actor)를 만들고 핸들을 반환하시오.
//! 2. set은 Set 명령을 보내고 완료를 기다리시오.
//! 3. get/delete/len은 대응하는 명령을 보내고 oneshot 응답을 Result로 반환하시오.
//! 4. run_actor는 Set/Get/Delete/Len 명령을 처리하며, 채널이 닫히면 종료하시오.
//! 5. shutdown(self)는 Sender를 drop하고 actor 태스크가 끝날 때까지 기다리시오.
//!
//! 제약 조건
//! - 공개 타입/메서드 시그니처를 변경하지 마시오.
//! - 저장소를 Arc<Mutex<...>>나 Arc<RwLock<...>>로 공유하지 말고 actor 태스크 내부에만 두시오.

use std::collections::HashMap;
use tokio::sync::{mpsc, oneshot};

pub enum ActorCommand {
    Set { key: String, value: String },
    Get { key: String, reply: oneshot::Sender<Option<String>> },
    Delete { key: String, reply: oneshot::Sender<bool> },
    Len { reply: oneshot::Sender<usize> },
}

pub struct ActorHandle {
    tx: mpsc::Sender<ActorCommand>,
    join: tokio::task::JoinHandle<()>,
}

impl ActorHandle {
    pub fn spawn() -> Self {
        todo!()
    }

    pub async fn set(&self, key: &str, value: &str) -> Result<(), &'static str> {
        let _ = (key, value);
        todo!()
    }

    pub async fn get(&self, key: &str) -> Result<Option<String>, &'static str> {
        let _ = key;
        todo!()
    }

    pub async fn delete(&self, key: &str) -> Result<bool, &'static str> {
        let _ = key;
        todo!()
    }

    pub async fn len(&self) -> Result<usize, &'static str> {
        todo!()
    }

    pub async fn shutdown(self) -> Result<(), &'static str> {
        todo!()
    }
}

pub async fn run_actor(mut rx: mpsc::Receiver<ActorCommand>) {
    todo!()
}
