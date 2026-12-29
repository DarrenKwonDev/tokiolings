//! Exercise 049 - RwLock
//!
//! 학습 목표
//! tokio::sync::RwLock으로 동시 읽기가 가능한 ConfigStore를 구현하고, 두 읽기 태스크가 read guard를 동시에 유지함을 확인한다.
//!
//! 요구사항
//! 1. ConfigStore::new로 빈 저장소를 만드시오.
//! 2. set은 key/value를 저장하고 기존 값을 덮어쓰시오.
//! 3. get은 key에 해당하는 값을 clone해 반환하시오.
//! 4. snapshot은 (key, value)를 key 오름차순으로 정렬해 반환하시오.
//! 5. len_synchronized는 read guard를 잡은 채 barrier.wait().await 한 뒤 저장소 길이를 반환하시오.
//!
//! 제약 조건
//! - 함수 시그니처와 ConfigStore의 공개 API를 변경하지 마시오.
//! - 내부 저장소는 tokio::sync::RwLock을 사용하시오.

use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::{Barrier, RwLock};

pub struct ConfigStore {
    inner: RwLock<HashMap<String, String>>,
}

impl ConfigStore {
    pub fn new() -> Self {
        todo!()
    }

    pub async fn set(&self, key: &str, value: &str) {
        todo!()
    }

    pub async fn get(&self, key: &str) -> Option<String> {
        todo!()
    }

    pub async fn snapshot(&self) -> Vec<(String, String)> {
        todo!()
    }

    pub async fn len_synchronized(&self, barrier: Arc<Barrier>) -> usize {
        todo!()
    }
}
