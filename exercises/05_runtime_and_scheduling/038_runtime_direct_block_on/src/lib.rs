//! Exercise 038 - Runtime 직접 생성 및 block_on
//!
//! 학습 목표
//! #[tokio::main] 없이 Builder로 current_thread 런타임을 만들고 block_on으로 비동기 파일 읽기를 실행한다.
//!
//! 요구사항
//! 1. load_watchlist에서 Builder::new_current_thread().enable_all().build()로 런타임을 직접 생성하시오.
//! 2. block_on으로 read_watchlist(path)를 실행해 결과를 반환하시오.
//! 3. #[tokio::main]을 사용하지 마시오.
//!
//! 제약 조건
//! - 함수 시그니처와 read_watchlist 함수를 변경하지 마시오.
//! - #[tokio::main]을 사용하지 마시오.

use std::path::{Path, PathBuf};

async fn read_watchlist(path: PathBuf) -> Result<Vec<String>, String> {
    let text = tokio::fs::read_to_string(path)
        .await
        .map_err(|err| format!("watchlist read failed: {err}"))?;
    Ok(text
        .lines()
        .map(str::trim)
        .filter(|line| !line.is_empty())
        .map(str::to_string)
        .collect())
}

pub fn load_watchlist(path: &Path) -> Result<Vec<String>, String> {
    todo!()
}
