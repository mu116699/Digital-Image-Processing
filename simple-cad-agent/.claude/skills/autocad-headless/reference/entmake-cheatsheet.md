# entmake 组码速查（L3：只有真需要写组码时才读）

| 实体 | 必填组码 | 说明 |
|---|---|---|
| `CIRCLE` | `0`, `100`×2, `10`, `40` | `10` 是圆心三维点 `(x y 0.0)`，`40` 是半径 |
| `LWPOLYLINE` | `0`, `100`×2, `90`, `70`, `10`×N | `90` 顶点数必须等于实际 `10` 的个数；`70` 的 bit0 = 闭合 |
| `LINE` | `0`, `100`×2, `10`, `11` | 起点 `10`，终点 `11` |
| `TEXT` | `0`, `100`×2, `10`, `40`, `1` | `40` 字高，`1` 是文本内容 |
| `MTEXT` | `0`, `100`×2, `10`, `40`, `41`, `1` | `41` 是字宽，`1` 是文本内容 |
| `LAYER` | `0`, `100`×2, `2`, `70`, `62`, `6` | `2` 名称，`62` 颜色号，`6` 线型 |
| `POINT` | `0`, `100`×2, `10` | 只有位置 |

## 完整写法（与 cad_make_scr.py 生成的完全一致）

圆：

```lisp
(entmake (list '(0 . "CIRCLE") '(100 . "AcDbEntity")
               '(8 . "0") '(100 . "AcDbCircle")
               (cons 10 (list 100.0000 100.0000 0.0))
               (cons 40 100.0000)))
```

矩形（闭合 LWPOLYLINE，`90` 必须写 4）：

```lisp
(entmake (list '(0 . "LWPOLYLINE") '(100 . "AcDbEntity")
               '(8 . "0") '(100 . "AcDbPolyline") '(90 . 4) '(70 . 1)
               (cons 10 (list 0.0000 0.0000))
               (cons 10 (list 300.0000 0.0000))
               (cons 10 (list 300.0000 200.0000))
               (cons 10 (list 0.0000 200.0000))))
```

## 按句柄定位与修改

```lisp
;; 删除
(if (setq e (handent "1A3")) (entdel e) (princ "NOTFOUND" f))

;; 移动：改 10 组码（要保留原来的 Z 值！丢成二维会让圆心/首顶点变形）
(setq e (handent "1A3"))
(setq d (entget e))
(setq ra (assoc 10 d))
(setq z (caddr (cdr ra)))
(entmod (subst (cons 10 (list 150.0 100.0 z)) ra d))
(entupd e)
```

## 读回常用组码

| 用途 | 取法 |
|---|---|
| 句柄 | `(cdr (assoc 5 (entget e)))` |
| 类型 | `(cdr (assoc 0 (entget e)))` |
| 图层 | `(cdr (assoc 8 (entget e)))` |
| 圆心 / 起点 | `(cdr (assoc 10 (entget e)))` |
| 多段线顶点 | 遍历 `(entget e)` 里所有 `(= (car x) 10)` 的项 |
| 闭合标志 | `(logand (cdr (assoc 70 d)) 1)` |

数值格式化一律 `(rtos (float v) 2 4)`（十进制、4 位小数），否则 `rtos` 在
`DIMZIN` 非零时会把末尾 0 吃掉，模型拿到的坐标会忽长忽短。
