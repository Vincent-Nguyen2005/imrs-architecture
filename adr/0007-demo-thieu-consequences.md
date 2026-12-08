# ADR-0007: Demo kiểm tra CI

## Status

Demo (Lab 7). ADR này chỉ dùng để minh họa workflow Docs Quality Check, không phải quyết định kiến trúc thật và không được merge vào `main`.

## Context

Lab 7 yêu cầu chứng minh workflow docs-as-code bắt được ADR thiếu mục bắt buộc. File này cố ý thiếu mục Consequences.

## Decision

Tạo một ADR thiếu mục Consequences trên nhánh demo để workflow báo đỏ, sau đó bổ sung mục này để workflow chuyển xanh.

## Consequences

Workflow chuyển từ đỏ sang xanh sau khi thêm mục này, chứng minh bước "Kiểm tra cấu trúc ADR" chặn được ADR thiếu mục bắt buộc. PR demo không được merge nên ADR-0007 không xuất hiện trên `main`.
