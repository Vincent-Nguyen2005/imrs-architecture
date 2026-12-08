# LAB 3 - DYNAMIC & BEHAVIORAL MODELING

- Môn học: CMU-SE 403
- Sinh viên/Nhóm: [SV CẦN LÀM: họ tên, MSSV]
- Công cụ: PlantUML 1.2024.8, render cục bộ. Mã nguồn trong [src/](src/), ảnh trong [images/](images/).

<!-- Rà soát: bản cũ chỉ có một đoạn PlantUML 2 lớp (RecordParser, VectorConnector) không thuộc yêu cầu Lab 3; thiếu C&C View, Sequence Diagram, phân tích độ trễ và legend → đã làm mới toàn bộ. Tên thành phần giữ theo đề Lab 3 và khớp Lab 2 (PostgreSQL). -->

Bối cảnh: bác sĩ ghi âm mô tả bệnh án, hệ thống chuyển giọng nói thành văn bản (Speech-to-Text, STT) bằng mô hình Whisper chạy nội bộ. Đây là tác vụ nặng, mất nhiều giây, nên được tách khỏi luồng request bằng hàng đợi thông điệp.

## 1. Component & Connector View

```plantuml
@startuml cc_view
title IMRS - Component & Connector View (luồng ghi âm bệnh án)
skinparam componentStyle uml2

component "WebClient\n(Browser)" as WC {
  portout "httpOut" as wc_out
}

component "APIGateway\n(Reverse Proxy)" as GW {
  portin "httpsIn" as gw_in
  portout "amqpPub" as gw_pub
  portout "sqlOut" as gw_sql
  portout "fileOut" as gw_file
}

queue "MessageQueue (RabbitMQ)\nexchange: audio.jobs\nqueue: transcription\nDLQ: transcription.dlq" as MQ {
  portin "amqpIn" as mq_in
  portout "amqpOut" as mq_out
}

component "TranscriptionWorker x N\n(Python, consumer group stt-workers,\nprefetch = 1)" as TW {
  portin "amqpConsume" as tw_in
  portout "sqlOut" as tw_sql
  portout "fileIn" as tw_file
}

database "Database\n(PostgreSQL)" as DB {
  portin "tcp5432" as db_in
}

storage "AudioStore\n(ổ đĩa nội bộ)" as FS {
  portin "fsIn" as fs_in
}

wc_out -down-> gw_in : HTTP/REST (HTTPS)\nPOST /audio\nGET /audio/{id}/status
gw_pub -down-> mq_in : AMQP 0-9-1\npublish job
mq_out -down-> tw_in : AMQP 0-9-1\nconsume + ACK
gw_sql -down-> db_in : SQL/TCP\ntạo job, đọc trạng thái
tw_sql -down-> db_in : SQL/TCP\nghi transcript
gw_file -down-> fs_in : file I/O\nlưu audio
tw_file -down-> fs_in : file I/O\nđọc audio

note right of TW
  Concurrency: N instance cùng tiêu thụ một queue
  (competing consumers). Mỗi message chỉ giao
  cho 1 worker; worker lỗi trước khi ACK thì
  message được giao lại cho worker khác.
  Tăng N để tăng thông lượng mà không đổi Gateway.
end note
@enduml
```

![C&C View](images/cc_view.svg)

| Connector | Từ port → tới port | Giao thức | Kiểu tương tác |
| --- | --- | --- | --- |
| C1 | WebClient.httpOut → APIGateway.httpsIn | HTTP/REST qua HTTPS | Đồng bộ request/response, nhưng POST trả ngay `202 Accepted` |
| C2 | APIGateway.amqpPub → MessageQueue.amqpIn | AMQP 0-9-1 (publisher confirm) | Bất đồng bộ, publish-subscribe qua exchange |
| C3 | MessageQueue.amqpOut → TranscriptionWorker.amqpConsume | AMQP 0-9-1 (consume + ACK thủ công) | Bất đồng bộ, competing consumers |
| C4, C5 | APIGateway.sqlOut, TranscriptionWorker.sqlOut → Database.tcp5432 | SQL qua TCP | Đồng bộ |
| C6, C7 | APIGateway.fileOut, TranscriptionWorker.fileIn → AudioStore.fsIn | File I/O | Đồng bộ |

Concurrency thể hiện ở `TranscriptionWorker x N`: N tiến trình cùng thuộc một consumer group, cùng tiêu thụ hàng đợi `transcription`. RabbitMQ giao mỗi message cho đúng một consumer. `prefetch = 1` để một worker chỉ giữ một job tại một thời điểm, job chưa ACK sẽ được giao lại nếu worker chết. AudioStore được thêm vào để message chỉ mang `audio_path` thay vì cả file audio (message nhỏ, broker không phải giữ dữ liệu lớn).

## 2. Sequence Diagram

```plantuml
@startuml sequence_transcription
title Bác sĩ gửi ghi âm bệnh án - xử lý bất đồng bộ
autonumber
actor "Bác sĩ" as Doc
participant "WebClient" as WC
participant "APIGateway" as GW
database "AudioStore" as FS
queue "MessageQueue\n(RabbitMQ)" as MQ
participant "TranscriptionWorker" as TW
participant "Whisper STT\n(GPU)" as STT
database "PostgreSQL" as DB

Doc -> WC : Ghi âm, bấm Gửi
activate WC
WC -> GW : POST /audio (multipart)
activate GW
GW -> FS : lưu file audio
activate FS
FS --> GW : audio_path
deactivate FS
GW -> DB : INSERT job(id, status=QUEUED)
activate DB
DB --> GW : job_id
deactivate DB
GW -> MQ : publish {job_id, audio_path}
activate MQ
MQ --> GW : publisher confirm
deactivate MQ
GW --> WC : 202 Accepted {job_id}
deactivate GW
WC --> Doc : "Đang xử lý..."
deactivate WC

== Xử lý nền (bất đồng bộ) ==
MQ -> TW : deliver message
activate MQ
activate TW
TW -> DB : UPDATE job status=PROCESSING
activate DB
DB --> TW : ok
deactivate DB
TW -> FS : đọc audio
activate FS
FS --> TW : bytes
deactivate FS
TW -> STT : transcribe(audio)
activate STT
alt STT thành công
  STT --> TW : transcript
  TW -> DB : INSERT transcript, status=DONE
  activate DB
  DB --> TW : commit ok
  deactivate DB
  TW -> MQ : basic.ack
  note right of MQ : Chỉ ACK sau khi lưu xong;\nworker chết trước ACK thì\nmessage được giao lại
else STT lỗi, còn lượt retry (attempt < 3)
  STT --> TW : error / timeout
  TW -> MQ : basic.nack(requeue) + retry_count+1
  note right of MQ : Retry có exponential backoff\n(qua delay queue)
else STT lỗi, hết lượt retry
  STT --> TW : error / timeout
  TW -> DB : UPDATE job status=FAILED
  activate DB
  DB --> TW : ok
  deactivate DB
  TW -> MQ : basic.reject(requeue=false)
  note right of MQ : Message chuyển sang\ntranscription.dlq
end
deactivate STT
deactivate TW
deactivate MQ

== Bác sĩ nhận kết quả (polling) ==
loop mỗi 2 s đến khi DONE hoặc FAILED
  WC -> GW : GET /audio/{job_id}/status
  activate WC
  activate GW
  GW -> DB : SELECT status, transcript
  activate DB
  DB --> GW : status (+ transcript)
  deactivate DB
  GW --> WC : 200 {status, transcript?}
  deactivate GW
  deactivate WC
end
WC --> Doc : Hiển thị transcript hoặc thông báo lỗi
@enduml
```

![Sequence Diagram](images/sequence_transcription.svg)

Những điểm đã bổ sung và sửa so với mã mẫu của đề (dòng 1 là lỗi trong mã mẫu; dòng 2 đến 6 là phần đề yêu cầu bổ sung):

| # | Lỗi hoặc thiếu sót | Cách xử lý |
| --- | --- | --- |
| 1 | MessageQueue bị `deactivate` sau khi nhận message, rồi lại gửi message cho worker mà không `activate` lại, nên thanh kích hoạt không hợp lệ | Kết thúc giao dịch publish bằng `deactivate MQ` sau publisher confirm (bước 8); mở lại bằng `activate MQ` khi bắt đầu giao message cho worker (bước 11) và đóng sau khối `alt` |
| 2 | Gateway không lưu file, không có job ID để bác sĩ tra cứu | Gateway lưu audio vào AudioStore (bước 3), tạo job `QUEUED` trong PostgreSQL (bước 5), trả `202 Accepted {job_id}` |
| 3 | Không có ACK, message có thể mất hoặc xử lý lặp | Worker chỉ `basic.ack` sau khi commit transcript (bước 20), đảm bảo at-least-once delivery |
| 4 | Bác sĩ không biết khi nào có kết quả | Vòng `loop` polling `GET /audio/{job_id}/status` (bước 27 đến 30). Có thể thay bằng WebSocket push để giảm số request |
| 5 | Không xử lý lỗi STT | Khối `alt` 3 nhánh: thành công / lỗi còn lượt retry (nack, retry có backoff) / hết lượt thì đánh dấu `FAILED` và chuyển sang dead-letter queue |
| 6 | Yêu cầu phân biệt lời gọi và phản hồi | Mọi phản hồi dùng `-->` nét đứt; mọi `activate` có `deactivate` tương ứng |

Vì delivery là at-least-once, worker phải **idempotent**: trước khi ghi transcript, kiểm tra job đã ở trạng thái `DONE` chưa để không ghi trùng khi message được giao lại.

## 3. Phân tích độ trễ: REST đồng bộ và hàng đợi bất đồng bộ

**Giả định minh họa** (không phải số đo; chỉ dùng để so sánh hai phương án): một bản ghi âm khoảng 2 phút cần **W_stt ≈ 20 s** để Whisper xử lý trên GPU. Gateway có thread pool **200 thread**. Cuối giờ đi buồng, có đợt cao điểm **λ ≈ 10 request/s** trong 1 phút.

**Phương án đồng bộ (REST).** Request `POST /audio` giữ kết nối và giữ một thread của gateway cho tới khi STT xong. Thread đó là **blocked thread**: không làm gì ngoài chờ I/O. Theo **Little's Law** (L = λW), số request đồng thời trong hệ là L = 10 × 20 = **200**, đúng bằng kích thước thread pool. Pool cạn (**thread pool exhaustion**): mọi request khác đến gateway, kể cả câu hỏi chat phác đồ vốn phải đạt TTFT ≤ 1,5 s (Lab 1, ASR-01), phải xếp hàng chờ thread trống. Hậu quả lan sang các tính năng không liên quan tới STT. Ngoài ra, nếu request vượt timeout của reverse proxy hoặc trình duyệt thì kết quả bị mất dù GPU đã xử lý xong. Bác sĩ phải nhìn màn hình chờ trong suốt 20 s.

**Phương án bất đồng bộ (queue).** Gateway chỉ lưu file, tạo job, publish message và trả `202 Accepted`. Thời gian giữ thread chỉ vài chục mili giây (giả định W_gw ≈ 50 ms), nên L = 10 × 0,05 = **0,5 thread**. Thread pool gần như không bị ảnh hưởng, các API khác vẫn nhanh. **Concurrency** chuyển từ "số thread bị khóa" sang "số worker chủ động kéo việc", có thể chỉnh N độc lập với gateway.

**Response time cảm nhận và thời gian hoàn tất là hai đại lượng khác nhau.** Async làm response time của `POST` giảm từ ~20 s xuống ~50 ms, nhưng thời gian hoàn tất bằng **queue latency** (thời gian message nằm chờ trong hàng) + 20 s xử lý. Nếu chỉ có 1 worker GPU, năng lực xử lý là 1/20 = 0,05 job/s, thấp hơn nhiều so với λ = 10 trong đợt cao điểm, nên hàng đợi dài ra và queue latency tăng (600 job đến trong 1 phút cần ~3,3 giờ để xử lý hết). Async **không tạo thêm năng lực**, nó chỉ hấp thụ đợt cao điểm và cô lập phần chậm. Muốn hoàn tất nhanh hơn vẫn phải tăng N hoặc dùng mô hình nhanh hơn. Lab 1 (TC-02) chỉ có 1 GPU dùng chung với LLM, nên N worker GPU bị giới hạn thực tế.

**Back-pressure.** Hàng đợi vô hạn chỉ chuyển vấn đề từ thread sang bộ nhớ broker. Cần giới hạn độ dài queue (`x-max-length`), `prefetch = 1` để worker không ôm việc quá sức, và khi queue đầy thì gateway trả `429/503` kèm thông báo "hệ thống đang bận, thử lại sau". Đây là cách báo ngược cho phía gửi biết hệ đã bão hòa thay vì âm thầm làm chậm mọi thứ.

**Đánh đổi của async:**

- **Eventual consistency**: ngay sau khi nhận `202`, transcript chưa tồn tại; giao diện phải hiển thị trạng thái `QUEUED/PROCESSING`.
- **Độ phức tạp**: thêm broker cần vận hành, theo dõi; phải xử lý message trùng (idempotency), message lỗi (DLQ), thứ tự message.
- **Cần cơ chế báo trạng thái**: polling tạo thêm request định kỳ; WebSocket giảm tải nhưng phức tạp hơn khi qua reverse proxy.
- **Khó debug hơn**: một yêu cầu đi qua nhiều tiến trình, cần correlation ID (`job_id`) trong mọi log.

**Kết luận.** Với tác vụ dài và nặng GPU như STT, async queue là lựa chọn đúng: nó bảo vệ thread pool của gateway, giữ cho các luồng nhạy độ trễ (chat RAG) không bị ảnh hưởng và cho phép mở rộng worker độc lập. Cái giá là thời gian hoàn tất không giảm, cộng thêm độ phức tạp vận hành.

## 4. Legend

| Ký hiệu | Sơ đồ | Ý nghĩa |
| --- | --- | --- |
| Hộp có biểu tượng component | C&C | Component chạy độc lập (tiến trình) |
| Ô vuông nhỏ trên cạnh hộp | C&C | **Port**: điểm tương tác có tên (`portin` nhận, `portout` gửi) |
| Mũi tên giữa hai port, nhãn giao thức | C&C | **Connector**: kênh tương tác, nhãn ghi giao thức (HTTP/REST, AMQP, SQL/TCP, file I/O) |
| Hình trụ nằm ngang | C&C, Sequence | Hàng đợi thông điệp (RabbitMQ) |
| Hình trụ đứng | C&C, Sequence | Cơ sở dữ liệu |
| `x N` trong tên | C&C | Nhiều instance chạy song song |
| `->` mũi tên liền | Sequence | Lời gọi / gửi thông điệp |
| `-->` mũi tên nét đứt | Sequence | Phản hồi / giá trị trả về |
| Thanh dọc trên lifeline | Sequence | Khoảng thời gian thành phần đang xử lý (`activate`/`deactivate`) |
| `alt` / `else` | Sequence | Các nhánh loại trừ nhau |
| `loop` | Sequence | Lặp lại tới khi thỏa điều kiện |
| `== ... ==` | Sequence | Phân cách các giai đoạn |
| Số đầu mũi tên | Sequence | Thứ tự bước (`autonumber`) |
