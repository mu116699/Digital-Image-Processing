# -*- coding: utf-8 -*-
"""cad_make_scr.py —— 把"画什么"翻译成 AutoLISP 脚本，并保证 .scr 落盘为 CRLF。

为什么单独一层：
  * entmake 直接写实体数据，不走命令行交互，
    因此完全不受界面语言（中文 zh-CN / 英文 en-US）影响；
  * 所有调试输出走 LISP 文件句柄，stdout 最终只留一句 (princ)，
    避免 (princ "文字") 污染命令流、被 _QSAVE 当成文件名（凭空生成 SAVED.dwg）。

列出实体（LIST）的 LISP 由本模块的 list_lisp() 生成，
输出格式刻意与文档一致：
    HANDLE=1A3 TYPE=CIRCLE LAYER=0 CX=100.0000 CY=100.0000 R=100.0000
    HANDLE=1A4 TYPE=LWPOLYLINE LAYER=0 N=4 CLOSED=1 PTS=0,0;300,0;300,200;0,200
"""
from __future__ import annotations

from pathlib import Path

# ---------------------------------------------------------------- 基础工具

def esc(s: str) -> str:
    """把文本安全地嵌进 LISP 双引号字符串。"""
    return s.replace("\\", "\\\\").replace('"', '\\"')


# 关键：accoreconsole 退出时不会自动存盘。不显式 QSAVE，entmake/entdel 只在内存里生效，
# dwg 字节数不变 —— 于是"执行成功但没效果"。所有修改类脚本都必须以它收尾。
QSAVE = '(command "_.QSAVE")'


def num(v: float) -> str:
    return f"{float(v):.4f}"


def write_scr(path: Path, lisp: str) -> Path:
    """写 .scr：强制 CRLF，且必须以换行结尾。

    两个坑都在这里堵：
      * LF 换行的脚本会被 accoreconsole 整段沉默忽略；
      * 末行没有换行同样会被忽略（单行 entmake 曾因此"执行成功但没效果"），
        所以无条件补一个 CRLF。
    """
    text = lisp.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\r\n")
    if not text.endswith("\r\n"):
        text += "\r\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


# ---------------------------------------------------------------- 画实体

def lisp_rect(x: float, y: float, w: float, h: float) -> str:
    """矩形 -> LWPOLYLINE。组码 90（顶点数）必须等于实际 cons 10 的个数。"""
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    body = "".join(f" (cons 10 (list {num(px)} {num(py)}))" for px, py in pts)
    return ("(entmake (list '(0 . \"LWPOLYLINE\") '(100 . \"AcDbEntity\")"
            " '(8 . \"0\") '(100 . \"AcDbPolyline\") '(90 . 4) '(70 . 1)"
            f"{body}))")


def lisp_circle(cx: float, cy: float, r: float) -> str:
    """圆 -> CIRCLE。组码 10 是圆心三维点，40 是半径。"""
    return ("(entmake (list '(0 . \"CIRCLE\") '(100 . \"AcDbEntity\")"
            " '(8 . \"0\") '(100 . \"AcDbCircle\")"
            f" (cons 10 (list {num(cx)} {num(cy)} 0.0)) (cons 40 {num(r)})))")


def insert_script(shape: str, out_file: Path, **kw) -> str:
    """插入实体 + 把新实体句柄写进状态文件 + QSAVE。

    entlast 取刚建的实体；组码 0 不对说明 entmake 没生效，写 INSERTED_NIL 便于判失败。
    """
    if shape == "rect":
        make = lisp_rect(kw["x"], kw["y"], kw["w"], kw["h"])
    else:
        make = lisp_circle(kw["cx"], kw["cy"], kw["r"])
    f = esc(str(out_file))
    want = "LWPOLYLINE" if shape == "rect" else "CIRCLE"
    return f"""{make}
(setq res (entlast) d (if res (entget res) nil))
(setq f (open "{f}" "w"))
(if (and d (= (cdr (assoc 0 d)) "{want}"))
  (princ (strcat "INSERTED HANDLE=" (cdr (assoc 5 d)) " TYPE=" (cdr (assoc 0 d))) f)
  (princ "INSERTED_NIL" f))
(close f)
{QSAVE}
(princ)
"""


# ---------------------------------------------------------------- 编辑 / 删除

def lisp_move(out_file: Path, handle: str, x: float, y: float) -> str:
    """按句柄移动：对组码 10 做 subst（CIRCLE 的圆心 / LWPOLYLINE 的首顶点）。"""
    f = esc(str(out_file))
    return f"""(defun cad-move (f hn tx ty / e d)
  (if (setq e (handent hn))
    (progn
      (setq d (entget e))
      (if (assoc 10 d)
        (progn
          (setq ra (assoc 10 d) rb (cdr ra))
          (setq z (if (caddr rb) (caddr rb) 0.0))
          (entmod (subst (cons 10 (list tx ty z)) ra d))
          (entupd e)
          (princ (strcat "MOVED HANDLE=" hn " X=" (rtos tx 2 4) " Y=" (rtos ty 2 4) " TY=" (cdr (assoc 0 d))) f))
        (princ (strcat "NOGTYPE HANDLE=" hn " TYPE=" (cdr (assoc 0 d))) f)))
    (princ (strcat "NOTFOUND HANDLE=" hn) f))
  (princ))
(setq f (open "{f}" "w"))
(cad-move f "{esc(handle)}" {num(x)} {num(y)})
(close f)
{QSAVE}
(princ)
"""


def lisp_delete(out_file: Path, handle: str) -> str:
    """按句柄删除：(handent) 定位 -> (entdel)。"""
    f = esc(str(out_file))
    return f"""(defun cad-del (f hn / e ty)
  (if (setq e (handent hn))
    (progn
      (setq ty (cdr (assoc 0 (entget e))))
      (entdel e)
      (princ (strcat "DELETED HANDLE=" hn " TYPE=" ty) f))
    (princ (strcat "NOTFOUND HANDLE=" hn) f))
  (princ))
(setq f (open "{f}" "w"))
(cad-del f "{esc(handle)}")
(close f)
{QSAVE}
(princ)
"""


# ---------------------------------------------------------------- 清空

def lisp_clear() -> str:
    """清空模型空间里的几何/注释类实体（模板自带图框时用）。"""
    return f"""(setq ss (ssget "_X" '((0 . "CIRCLE,LWPOLYLINE,LINE,ARC,POINT,TEXT,MTEXT"))))
(setq i 0)
(if ss
  (repeat (sslength ss)
    (entdel (ssname ss i))
    (setq i (1+ i))))
{QSAVE}
(princ)
"""


# ---------------------------------------------------------------- 读回

def lisp_list(out_file: Path) -> str:
    """读回实体：只取几何/注释类实体（模型空间 + 布局一视同仁）。

    注意两个反向事实（实测）：
      * (ssget "_X" '((410 . "Model"))) 在本机会返回 nil，
        模型空间标识实际是 "Model"（S=ACAD_MODEL），按类型过滤最稳；
      * 不过滤的话会把图层表之类的表记录也数进来。
    """
    f = esc(str(out_file))
    return f"""(defun cad-fmt1 (v) (rtos (float v) 2 4))
(defun cad-pt (pt)
  (strcat (cad-fmt1 (car pt)) "," (cad-fmt1 (cadr pt))))
(defun cad-line (e / d ty ly s v pt)
  (setq d (entget e)
        ty (cdr (assoc 0 d))
        ly (if (assoc 8 d) (cdr (assoc 8 d)) "0"))
  (cond
    ((= ty "CIRCLE")
      (setq pt (cdr (assoc 10 d)))
      (princ (strcat "HANDLE=" (cdr (assoc 5 d)) " TYPE=CIRCLE LAYER=" ly
        " CX=" (cad-fmt1 (car pt)) " CY=" (cad-fmt1 (cadr pt))
        " R=" (cad-fmt1 (cdr (assoc 40 d))) "\\n") f))
    ((= ty "LWPOLYLINE")
      (setq s "" v 0)
      (foreach pt d
        (if (= (car pt) 10)
          (setq s (strcat s (if (= v 0) "" ";") (cad-pt (cdr pt)))
                v (1+ v))))
      (princ (strcat "HANDLE=" (cdr (assoc 5 d)) " TYPE=LWPOLYLINE LAYER=" ly
        " N=" (itoa v)
        " CLOSED=" (itoa (if (assoc 70 d) (logand (cdr (assoc 70 d)) 1) 0))
        " PTS=" s "\\n") f))
    ((= ty "LINE")
      (princ (strcat "HANDLE=" (cdr (assoc 5 d)) " TYPE=LINE LAYER=" ly
        " P10=" (cad-pt (cdr (assoc 10 d)))
        " P11=" (cad-pt (cdr (assoc 11 d))) "\\n") f))
    (t
      (princ (strcat "HANDLE=" (cdr (assoc 5 d)) " TYPE=" ty " LAYER=" ly "\\n") f)))
  (princ)
)
(setq f (open "{f}" "w"))
(setq ss (ssget "_X" '((0 . "CIRCLE,LWPOLYLINE,LINE,ARC,POINT,TEXT,MTEXT"))))
(setq ntot (if ss (sslength ss) 0))
(princ (strcat "COUNT=" (itoa ntot) "\\n") f)
(setq i 0)
(if ss
  (repeat ntot
    (cad-line (ssname ss i))
    (setq i (1+ i))))
(princ (strcat "END COUNT=" (itoa ntot) "\\n") f)
(close f)
(princ)
"""
