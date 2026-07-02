from fastapi import FastAPI, HTTPException, status, Query
from typing import Optional
from pydantic import BaseModel, Field, field_validator

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18},
]


class Student(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    age: int = Field(gt=0)

    @field_validator("name", "code", "email")
    @classmethod
    def strip_string(cls, value: str):
        stripped = value.strip()
        if not stripped:
            raise ValueError("Không được để trống")
        return stripped


@app.get("/students", status_code=status.HTTP_200_OK, tags=["Students"])
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None, ge=0),
    max_age: Optional[int] = Query(None, ge=0),
):
    result = students

    if keyword:
        kw = keyword.lower()
        result = [
            s for s in result
            if kw in s["name"].lower() or kw in s["code"].lower() or kw in s["email"].lower()
        ]

    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]

    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return {"status": "success", 
            "message": "Lấy danh sách sinh viên thành công",
            "data": result}


@app.get("/students/{student_id}", tags=["Students"])
def get_student_by_id(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return {"status": "success", 
                    "message": "Lấy chi tiết sinh viên thành công", 
                    "data": s}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")


@app.post("/students", status_code=status.HTTP_201_CREATED, tags=["Students"])
def post_student(student: Student):
    for s in students:
        if s["code"] == student.code:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Code đã tồn tại")

    new_id = (max((s["id"] for s in students), default=0)) + 1
    new_student = {
        "id": new_id,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age,
    }
    students.append(new_student)
    return {"status": "success", 
            "message": "Thêm sinh viên thành công", 
            "data": new_student}


@app.put("/students/{student_id}", tags=["Students"])
def put_student(student_id: int, student_data: Student):
    for index, s in enumerate(students):
        if s["id"] == student_id:
            students[index].update(
                code=student_data.code,
                name=student_data.name,
                email=student_data.email,
                age=student_data.age,
            )
            return {"status": "success", 
                    "message": "Cập nhật sinh viên thành công", 
                    "data": students[index]}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")


@app.delete("/students/{student_id}", status_code=status.HTTP_200_OK, tags=["Students"])
def delete_student(student_id: int):
    for index, s in enumerate(students):
        if s["id"] == student_id:
            deleted = students.pop(index)
            return {"status": "success", 
                    "message": "Xoá sinh viên thành công", 
                    "data": deleted}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")