from typing import Optional
from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI(title="Course Management API")

# 1. Dữ liệu mẫu (Khởi tạo database giả lập trong RAM)
courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

# 2. Pydantic Models để Validate dữ liệu (Điều kiện xử lý)
class CourseCreate(BaseModel):
    code: str = Field(..., min_length=1, description="Mã khóa học duy nhất")
    name: str = Field(..., min_length=1, description="Tên khóa học (không được rỗng)")
    duration: int = Field(..., gt=0, description="Thời lượng phải lớn hơn 0")
    fee: int = Field(..., ge=0, description="Học phí phải lớn hơn hoặc bằng 0")

class CourseUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1)
    name: Optional[str] = Field(None, min_length=1)
    duration: Optional[int] = Field(None, gt=0)
    fee: Optional[int] = Field(None, ge=0)


# 3. Các Endpoints API

# [GET] Lấy danh sách + Tìm kiếm & Lọc nâng cao
@app.get("/courses", status_code=status.HTTP_200_OK)
def get_courses(
    keyword: Optional[str] = Query(None, description="Tìm theo name hoặc code"),
    min_fee: Optional[int] = Query(None, ge=0, description="Học phí tối thiểu"),
    max_fee: Optional[int] = Query(None, ge=0, description="Học phí tối đa")
):
    filtered_courses = courses
    
    # Lọc theo từ khóa (keyword)
    if keyword:
        keyword_lower = keyword.lower()
        filtered_courses = [
            c for c in filtered_courses 
            if keyword_lower in c["name"].lower() or keyword_lower in c["code"].lower()
        ]
        
    # Lọc theo học phí tối thiểu (min_fee)
    if min_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] >= min_fee]
        
    # Lọc theo học phí tối đa (max_fee)
    if max_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] <= max_fee]
        
    return filtered_courses


# [GET] Lấy chi tiết một khóa học theo ID
@app.get("/courses/{course_id}", status_code=status.HTTP_200_OK)
def get_course_by_id(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course
    raise HTTPException(status_code=404, detail="Course not found")


# [POST] Thêm khóa học mới
@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course_data: CourseCreate):
    # Kiểm tra điều kiện: code không được trùng
    for course in courses:
        if course["code"] == course_data.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Course code '{course_data.code}' already exists"
            )
            
    # Tự động tăng ID
    new_id = max([c["id"] for c in courses]) + 1 if courses else 1
    
    new_course = {
        "id": new_id,
        "code": course_data.code,
        "name": course_data.name,
        "duration": course_data.duration,
        "fee": course_data.fee
    }
    courses.append(new_course)
    return new_course


# [PUT] Cập nhật thông tin khóa học
@app.put("/courses/{course_id}", status_code=status.HTTP_200_OK)
def update_course(course_id: int, update_data: CourseUpdate):
    # Tìm khóa học cần sửa
    target_course = None
    for course in courses:
        if course["id"] == course_id:
            target_course = course
            break
            
    if not target_course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    # Nếu cập nhật code, phải kiểm tra trùng lặp với các khóa học KHÁC
    if update_data.code and update_data.code != target_course["code"]:
        for course in courses:
            if course["code"] == update_data.code:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, 
                    detail=f"Course code '{update_data.code}' already exists"
                )
                
    # Cập nhật các trường dữ liệu có sự thay đổi (nếu có truyền lên)
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        target_course[key] = value
        
    return target_course


# [DELETE] Xóa khóa học
@app.delete("/courses/{course_id}", status_code=status.HTTP_200_OK)
def delete_course(course_id: int):
    for index, course in enumerate(courses):
        if course["id"] == course_id:
            deleted_course = courses.pop(index)
            return {"message": "Course deleted successfully", "course": deleted_course}
            
    raise HTTPException(status_code=404, detail="Course not found")