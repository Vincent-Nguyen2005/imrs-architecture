# LAB 2 - STATIC STRUCTURAL MODELING

- Môn học: CMU-SE 403
- Sinh viên/Nhóm: [SV CẦN LÀM: họ tên, MSSV]
- Công cụ: PlantUML 1.2024.8 (render cục bộ bằng `java -jar plantuml.jar -tpng`)

<!-- Rà soát: bản cũ vẽ cả 3 sơ đồ bằng Mermaid trong khi đề yêu cầu PlantUML; Layered View dùng cặp mũi tên request/response hai chiều nên có mũi tên đi lên (vi phạm phụ thuộc một chiều); Class Diagram thiếu interface/realization, thiếu enum EntityType, thiếu filterByConfidence; Data Model để AILog phụ thuộc Patient thay vì người dùng/bác sĩ → đã vẽ lại toàn bộ bằng PlantUML, giữ nội dung đúng (tên lớp, PK/FK, phần thuyết minh). -->

Mã nguồn từng sơ đồ nằm trong [src/](src/), ảnh render nằm trong [images/](images/).

## 1. Layered View

```plantuml
@startuml layered_view
title IMRS - Layered View
skinparam packageStyle rectangle
skinparam defaultTextAlignment center

package "Presentation Layer" as P {
  component WebUIController
  component SpeechInterface
}
package "Business Logic Layer" as B {
  component QueryOrchestrator
  component RecordParser
  component PIIRedactor
}
package "Persistence Layer" as S {
  component RelationalDBConnector
  component VectorDBConnector
}
package "Database Layer" as D {
  database PostgreSQL
  database Qdrant
}

' Presentation -> Business (chi lop ke duoi)
WebUIController -down-> QueryOrchestrator : request
SpeechInterface -down-> QueryOrchestrator : text query
WebUIController -down-> RecordParser : upload record

' Business -> Persistence
QueryOrchestrator -down-> RelationalDBConnector : read/write records
QueryOrchestrator -down-> VectorDBConnector : vector search
RecordParser -down-> RelationalDBConnector : save entities
PIIRedactor -down-> RelationalDBConnector : load PII dictionary

' Persistence -> Database
RelationalDBConnector -down-> PostgreSQL : SQL
VectorDBConnector -down-> Qdrant : REST/gRPC

' Sap xep trong lop (khong phai phu thuoc)
QueryOrchestrator -[hidden]right- PIIRedactor
@enduml
```

![Layered View](images/layered_view.svg)

Kiểm tra quy tắc phân lớp:

- Mọi phụ thuộc dùng `-down->`, chỉ đi từ một lớp xuống **lớp kề dưới**. Không có mũi tên đi lên, không có vòng lặp.
- Không nhảy cóc: Presentation không gọi thẳng Persistence hay Database. Business Logic không gọi thẳng PostgreSQL/Qdrant.
- Dữ liệu trả về (response) đi ngược chiều mũi tên nhưng **không** được vẽ thành phụ thuộc riêng: mũi tên biểu diễn "phụ thuộc vào", không phải luồng dữ liệu.
- Phụ thuộc trong cùng lớp (QueryOrchestrator gọi PIIRedactor trước khi gửi ngữ cảnh sang LLM) không vẽ ở view này để giữ view tập trung vào quan hệ giữa các lớp. Luồng chi tiết nằm ở sơ đồ RAG của Lab 4.

## 2. RecordParser Class Diagram

```plantuml
@startuml class_recordparser
title RecordParser - Class Diagram
skinparam classAttributeIconSize 0

enum FileType {
  PDF
  IMAGE
}
enum RecordStatus {
  UPLOADED
  PARSING
  PARSED
  FAILED
}
enum EntityType {
  DRUG
  DIAGNOSIS
  DOSAGE
  SYMPTOM
  PROCEDURE
}

class PatientRecord {
  - recordId : UUID
  - patientId : UUID
  - fileType : FileType
  - status : RecordStatus
  - filePath : String
  - uploadedAt : DateTime
  + getRecordId() : UUID
  + getFileType() : FileType
  + markStatus(s : RecordStatus) : void
}

class RecordParser {
  - textExtractors : Map<FileType, ITextExtractor>
  - entityExtractor : IEntityExtractor
  - parserVersion : String
  + parseRecord(record : PatientRecord) : MedicalEntities
  # detectFileType(record : PatientRecord) : FileType
  # extractText(record : PatientRecord) : String
  # runNER(text : String) : List<MedicalEntity>
  - validate(entities : List<MedicalEntity>) : boolean
}

interface ITextExtractor <<interface>> {
  + extract(filePath : String) : String
  + supports(type : FileType) : boolean
}
class PdfTextExtractor {
  + extract(filePath : String) : String
  + supports(type : FileType) : boolean
}
class OcrTextExtractor {
  - language : String
  + extract(filePath : String) : String
  + supports(type : FileType) : boolean
}

interface IEntityExtractor <<interface>> {
  + extractEntities(text : String) : List<MedicalEntity>
}
class MedicalNERModel {
  - modelPath : String
  - modelVersion : String
  + extractEntities(text : String) : List<MedicalEntity>
}

class MedicalEntities {
  - recordId : UUID
  - entities : List<MedicalEntity>
  - createdAt : DateTime
  + filterByConfidence(threshold : float) : MedicalEntities
  + getByType(type : EntityType) : List<MedicalEntity>
  + exportToJSON() : String
  + getEntityCount() : int
}

class MedicalEntity {
  - text : String
  - type : EntityType
  - confidence : float
  - startOffset : int
  - endOffset : int
}

' Quan he goc cua de
RecordParser .right.> PatientRecord : uses
RecordParser -down-> MedicalEntities : creates

' Realization
PdfTextExtractor ..|> ITextExtractor
OcrTextExtractor ..|> ITextExtractor
MedicalNERModel ..|> IEntityExtractor

' Association co boi so
RecordParser "1" --> "1..*" ITextExtractor : textExtractors
RecordParser "1" --> "1" IEntityExtractor : entityExtractor

' Composition
MedicalEntities "1" *-- "0..*" MedicalEntity : contains

' Dependency den enum
MedicalEntity ..> EntityType
PatientRecord ..> FileType
PatientRecord ..> RecordStatus
@enduml
```

![RecordParser Class Diagram](images/class_recordparser.svg)

Điểm thiết kế chính:

- Giữ đúng hai quan hệ gốc của đề: `RecordParser .right.> PatientRecord : uses` và `RecordParser -down-> MedicalEntities : creates`.
- `ITextExtractor` có 2 implementation (`PdfTextExtractor`, `OcrTextExtractor` cho ảnh đơn thuốc). `IEntityExtractor` có implementation `MedicalNERModel`. RecordParser chỉ biết interface, nên đổi engine OCR/NER không phải sửa RecordParser.
- `MedicalEntities` **sở hữu** (composition) danh sách `MedicalEntity`: một thực thể không tồn tại độc lập khi kết quả trích xuất bị xóa.
- `filterByConfidence(threshold)` trả về một `MedicalEntities` mới chỉ gồm thực thể có độ tin cậy ≥ ngưỡng. Ngưỡng là tham số, không cố định trong thiết kế.

## 3. Data Model

```plantuml
@startuml data_model
title IMRS - Data Model (IE notation)
hide circle
skinparam linetype ortho

entity "Patient" as patient {
  * patient_id : UUID <<PK>>
  --
  * full_name : VARCHAR(120)
  * date_of_birth : DATE
  gender : VARCHAR(10)
  * created_at : TIMESTAMP
}

entity "AppUser" as appuser {
  * user_id : UUID <<PK>>
  --
  * username : VARCHAR(60) <<UNIQUE>>
  * role : VARCHAR(20)
  * department : VARCHAR(60)
}

entity "MedicalRecord" as record {
  * record_id : UUID <<PK>>
  --
  * patient_id : UUID <<FK>>
  * uploaded_by : UUID <<FK>>
  * file_type : VARCHAR(10)
  * status : VARCHAR(20)
  file_path : VARCHAR(255)
  entities_json : JSONB
  * uploaded_at : TIMESTAMP
}

entity "AILog" as ailog {
  * log_id : UUID <<PK>>
  --
  * user_id : UUID <<FK>>
  record_id : UUID <<FK>> (nullable)
  * query_text_redacted : TEXT
  response_text : TEXT
  * model_version : VARCHAR(40)
  cited_doc_ids : TEXT[]
  * created_at : TIMESTAMP
}

patient ||--o{ record : "1 : 0..* has"
appuser ||--o{ record : "1 : 0..* uploads"
appuser ||--o{ ailog : "1 : 0..* performs"
record |o--o{ ailog : "0..1 : 0..* about"
@enduml
```

![Data Model](images/data_model.svg)

| Quan hệ | Bội số | Ý nghĩa |
| --- | --- | --- |
| Patient - MedicalRecord | 1 : 0..* | Một bệnh nhân có không hoặc nhiều bệnh án; mỗi bệnh án thuộc đúng một bệnh nhân (`patient_id` NOT NULL) |
| AppUser - MedicalRecord | 1 : 0..* | Mỗi bệnh án ghi lại bác sĩ đã tải lên (`uploaded_by`) |
| AppUser - AILog | 1 : 0..* | Mỗi lượt dùng AI gắn với đúng một người dùng (bác sĩ) để truy vết (ASR-02) |
| MedicalRecord - AILog | 0..1 : 0..* | Lượt hỏi đáp phác đồ có thể không gắn bệnh án (`record_id` nullable); lượt phân tích bệnh án thì gắn đúng một bệnh án |

Liên kết giữa Patient và AILog là **gián tiếp** qua MedicalRecord (`Patient 1 — 0..* MedicalRecord 0..1 — 0..* AILog`). Không đặt `patient_id` trực tiếp trong AILog để tránh lưu trùng định danh bệnh nhân trong bảng nhật ký; khi cần truy vết "những lượt AI nào liên quan bệnh nhân X" thì JOIN qua `record_id`.

AILog chỉ lưu `query_text_redacted` (câu hỏi đã qua PIIRedactor) và `model_version` để kiểm toán. Các cột như `full_name`, `entities_json` chứa PII nên cần mã hóa khi lưu và phân quyền truy cập.

## 4. Diagram Legend

| Ký hiệu PlantUML | Hình vẽ | Ý nghĩa |
| --- | --- | --- |
| `-down->` (Layered View) | Mũi tên liền | **Phụ thuộc giữa các lớp**: thành phần nguồn gọi/dùng thành phần đích ở lớp kề dưới |
| `A "1" --> "1..*" B` | Mũi tên liền, có bội số | **Association** có hướng: A giữ tham chiếu tới B lâu dài (là thuộc tính của A) |
| `A ..> B` | Mũi tên nét đứt, đầu mở | **Dependency**: A chỉ dùng B tạm thời (tham số, kiểu trả về, biến cục bộ); B đổi thì A có thể phải đổi |
| `A ..\|> I` | Nét đứt, đầu tam giác rỗng | **Realization**: lớp A hiện thực interface I |
| `A *-- B` | Nét liền, đầu hình thoi đặc | **Composition**: A sở hữu B, vòng đời B phụ thuộc A |
| `-` / `+` / `#` | Tiền tố thuộc tính, phương thức | private / public / protected |
| `<<interface>>`, `E` | Khuôn mẫu, ký hiệu E | Interface, enum |
| `\|\|--o{` | IE (crow's foot) | Một (bắt buộc) với không hoặc nhiều |
| `\|o--o{` | IE | Không hoặc một với không hoặc nhiều |
| `*` trước cột, `<<PK>>`, `<<FK>>` | Data Model | Cột bắt buộc (NOT NULL), khóa chính, khóa ngoại |

## 5. Modifiability Analysis

### 5.1 Phân lớp cô lập thay đổi công nghệ lưu trữ

Kiến trúc phân lớp tách logic nghiệp vụ khỏi truy cập dữ liệu. RelationalDBConnector và VectorDBConnector gói toàn bộ thao tác đặc thù của từng CSDL. Nếu thay Qdrant bằng Milvus hoặc pgvector, thay đổi chủ yếu nằm trong VectorDBConnector, miễn là interface của connector giữ ổn định với nơi gọi. QueryOrchestrator, RecordParser và lớp Presentation không cần sửa. Lý do là phụ thuộc chỉ đi một chiều xuống dưới: một lớp chỉ biết lớp kề dưới, nên tác động của thay đổi ở tầng Database dừng lại ở tầng Persistence (tactic *Restrict Dependencies*, *Use an Intermediary*). Lập luận tương tự áp dụng khi đổi PostgreSQL sang CSDL quan hệ khác.

### 5.2 Interface cho phép thay engine OCR và NER

RecordParser phụ thuộc vào `ITextExtractor` và `IEntityExtractor` chứ không phụ thuộc lớp cụ thể (tactic *Abstract Common Services*, *Encapsulate*). Khi bệnh viện muốn đổi từ NER dựa trên luật sang mô hình NLP y khoa mới, chỉ cần viết một lớp mới hiện thực `IEntityExtractor` và đăng ký nó. RecordParser, MedicalEntities và PIIRedactor không thay đổi. Thêm định dạng đầu vào mới (ví dụ ảnh DICOM) cũng chỉ là thêm một `ITextExtractor`. Thêm loại thực thể mới chỉ cần thêm giá trị vào enum `EntityType`.

### 5.3 Thêm kênh giao tiếp và thay đổi dữ liệu

WebUIController và SpeechInterface cùng phụ thuộc QueryOrchestrator, nên thêm kênh mới (ứng dụng di động) không đòi hỏi sửa logic nghiệp vụ. Trong Data Model, tách AILog khỏi Patient và gắn nó với người dùng giúp thay đổi chính sách kiểm toán không ảnh hưởng tới bảng bệnh nhân. Tuy vậy, thay đổi trường dùng chung, ràng buộc hoặc quan hệ vẫn cần migration và cập nhật các truy vấn phụ thuộc. Đây là giới hạn của modifiability ở tầng dữ liệu.
