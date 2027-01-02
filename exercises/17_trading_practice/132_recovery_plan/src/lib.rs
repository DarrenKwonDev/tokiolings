//! Exercise 132 - 시작 시 파일·카탈로그 복구 계획
//!
//! 학습 목표
//! 로컬 데이터 파일과 카탈로그 상태를 대조해 업로드·고아 등록·격리·업로드 후 삭제·누락 표시를 결정하는 복구 계획을 계산한다.
//!
//! 요구사항
//! 1. plan_recovery는 본 로컬 파일을 path 오름차순으로 정렬해 처리한 뒤, 그 순서대로 upload_jobs를 채우시오.
//! 2. 카탈로그 path와 매칭되는 로컬 파일이 status Uploaded면 removed_after_upload += 1로 세고 upload_jobs에 넣지 마시오.
//! 3. 카탈로그 Local이면 valid_footer가 true일 때 upload_jobs에 path를, false일 때 quarantined += 1을 하시오.
//! 4. 카탈로그 Corrupt/Missing이면 로컬 파일이 있어도 아무것도 하지 마시오.
//! 5. 카탈로그에 없는 로컬 파일은 valid_footer가 true면 registered_orphans += 1과 upload_jobs 추가, false면 quarantined += 1을 하시오.
//! 6. 로컬 파일 목록에 없는 카탈로그 Local 항목마다 marked_missing += 1을 하시오.
//!
//! 제약 조건
//! - 구조체/함수 시그니처를 변경하지 마시오.
//! - 입력 슬라이스를 변경하지 마시오. 결과는 입력 순서와 무관하게 path 순서로 결정적이어야 합니다.

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CatalogStatus {
    Local,
    Uploaded,
    Corrupt,
    Missing,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct LocalFile {
    pub path: String,
    pub valid_footer: bool,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CatalogFile {
    pub path: String,
    pub status: CatalogStatus,
}

#[derive(Debug, Default, PartialEq, Eq)]
pub struct RecoveryPlan {
    pub upload_jobs: Vec<String>,
    pub registered_orphans: u64,
    pub quarantined: u64,
    pub removed_after_upload: u64,
    pub marked_missing: u64,
}

pub fn plan_recovery(local_files: &[LocalFile], catalog: &[CatalogFile]) -> RecoveryPlan {
    todo!()
}
