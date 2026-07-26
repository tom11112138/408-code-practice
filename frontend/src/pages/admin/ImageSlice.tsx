import { useEffect, useRef, useState } from 'react'
import { Stage, Layer, Image as KonvaImage, Rect, Transformer } from 'react-konva'
import type Konva from 'konva'
import client from '../../api/client'
import type { ImageUploadResponse, ProblemSlice, ProblemSliceCreate } from '../../api/types'

interface BoxRect {
  id: string
  x: number
  y: number
  width: number
  height: number
}

export default function ImageSlice() {
  const [imageInfo, setImageInfo] = useState<ImageUploadResponse | null>(null)
  const [image, setImage] = useState<HTMLImageElement | null>(null)
  const [boxes, setBoxes] = useState<BoxRect[]>([])
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [uploading, setUploading] = useState(false)
  const [slices, setSlices] = useState<ProblemSlice[]>([])
  const [error, setError] = useState<string | null>(null)
  const [scale, setScale] = useState(1) // 显示缩放比例

  const stageRef = useRef<Konva.Stage>(null)
  const transformerRef = useRef<Konva.Transformer>(null)
  const isDrawingRef = useRef(false)
  const startPosRef = useRef<{ x: number; y: number } | null>(null)
  const drawingIdRef = useRef<string | null>(null)

  // 加载已有切片列表
  const fetchSlices = async () => {
    try {
      const res = await client.get<ProblemSlice[]>('/api/admin/problem-slices')
      setSlices(res.data)
    } catch {}
  }
  useEffect(() => {
    fetchSlices()
  }, [])

  // 图片加载
  useEffect(() => {
    if (!imageInfo?.url) return
    const img = new window.Image()
    img.crossOrigin = 'anonymous'
    img.src = imageInfo.url
    img.onload = () => {
      setImage(img)
      // 根据容器宽度自适应缩放
      const maxW = 900
      setScale(img.width > maxW ? maxW / img.width : 1)
    }
  }, [imageInfo])

  // Transformer 跟随选中
  useEffect(() => {
    if (!transformerRef.current || !stageRef.current) return
    const node = selectedId ? stageRef.current.findOne(`#${selectedId}`) : null
    transformerRef.current.nodes(node ? [node] : [])
    transformerRef.current.getLayer()?.batchDraw()
  }, [selectedId, boxes])

  // 上传图片
  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    setError(null)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const res = await client.post<ImageUploadResponse>('/api/admin/images/upload', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setImageInfo(res.data)
      setBoxes([])
      setSelectedId(null)
    } catch (err: any) {
      setError(err.response?.data?.detail || '上传失败')
    } finally {
      setUploading(false)
    }
  }

  // 鼠标按下：在空白处开始绘制新框
  const handleMouseDown = (e: any) => {
    if (!imageInfo) return
    const target = e.target
    // 仅在点击空白或图片本身时开始绘制
    if (target === target.getStage() || target.getClassName() === 'Image') {
      setSelectedId(null)
      const stage = target.getStage()
      const pos = stage.getPointerPosition()
      if (!pos) return
      isDrawingRef.current = true
      startPosRef.current = pos
      const id = `box-${Date.now()}`
      drawingIdRef.current = id
      setBoxes((b) => [...b, { id, x: pos.x, y: pos.y, width: 0, height: 0 }])
    }
  }

  // 鼠标移动：调整正在绘制的框
  const handleMouseMove = (e: any) => {
    if (!isDrawingRef.current || !startPosRef.current) return
    const stage = e.target.getStage()
    const pos = stage.getPointerPosition()
    if (!pos) return
    const start = startPosRef.current
    const x = Math.min(start.x, pos.x)
    const y = Math.min(start.y, pos.y)
    const width = Math.abs(pos.x - start.x)
    const height = Math.abs(pos.y - start.y)
    const id = drawingIdRef.current
    setBoxes((bs) => bs.map((b) => (b.id === id ? { ...b, x, y, width, height } : b)))
  }

  // 鼠标抬起：结束绘制
  const handleMouseUp = () => {
    isDrawingRef.current = false
    startPosRef.current = null
    const id = drawingIdRef.current
    drawingIdRef.current = null
    // 移除过小的框
    setBoxes((bs) => bs.filter((b) => b.width > 5 && b.height > 5))
    if (id) setSelectedId(id)
  }

  // 删除选中框
  const handleDeleteSelected = () => {
    if (!selectedId) return
    setBoxes((bs) => bs.filter((b) => b.id !== selectedId))
    setSelectedId(null)
  }

  // 保存切片到后端（box 坐标是显示坐标，需转换为原图坐标）
  const handleSaveBox = async (box: BoxRect) => {
    if (!imageInfo) return
    const payload: ProblemSliceCreate = {
      source_image_path: imageInfo.path,
      original_width: imageInfo.width,
      original_height: imageInfo.height,
      x: Math.round(box.x / scale),
      y: Math.round(box.y / scale),
      width: Math.round(box.width / scale),
      height: Math.round(box.height / scale),
    }
    try {
      await client.post('/api/admin/problem-slices', payload)
      alert('切片已保存')
      fetchSlices()
    } catch (err: any) {
      setError(err.response?.data?.detail || '保存失败')
    }
  }

  // 删除切片
  const handleDeleteSlice = async (s: ProblemSlice) => {
    if (!confirm('确定删除该切片？')) return
    try {
      await client.delete(`/api/admin/problem-slices/${s.id}`)
      fetchSlices()
    } catch {}
  }

  const selectedBox = boxes.find((b) => b.id === selectedId) || null

  // 显示尺寸
  const displayW = (image?.width || 0) * scale
  const displayH = (image?.height || 0) * scale

  return (
    <div className="p-4">
      <h1 className="text-xl font-semibold mb-4">图片切片</h1>

      {error && (
        <div className="mb-3 text-sm text-red-600 bg-red-50 border border-red-200 rounded px-3 py-2">
          {error}
          <button onClick={() => setError(null)} className="ml-2 text-red-400">
            ×
          </button>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* 左侧：上传 + 画布 */}
        <div className="lg:col-span-2 bg-white rounded-lg shadow-sm border border-gray-200 p-4">
          <div className="mb-3 flex items-center gap-3 flex-wrap">
            <input
              type="file"
              accept="image/*"
              onChange={handleUpload}
              disabled={uploading}
              className="text-sm"
            />
            {uploading && <span className="text-sm text-gray-500">上传中...</span>}
            {selectedId && (
              <button
                onClick={handleDeleteSelected}
                className="px-3 py-1 text-sm bg-red-500 text-white rounded hover:bg-red-600"
              >
                删除选中框
              </button>
            )}
            {imageInfo && (
              <span className="text-xs text-gray-500">
                原图：{imageInfo.width}×{imageInfo.height}，显示缩放：{(scale * 100).toFixed(0)}%
              </span>
            )}
          </div>
          <p className="text-xs text-gray-400 mb-2">
            提示：在图片上按住鼠标拖动可创建裁剪框；选中框后可拖动或缩放；按 Delete 或点击"删除选中框"移除。
          </p>

          {imageInfo ? (
            <div className="overflow-auto border border-gray-200 inline-block">
              <Stage
                ref={stageRef}
                width={displayW}
                height={displayH}
                onMouseDown={handleMouseDown}
                onMouseMove={handleMouseMove}
                onMouseUp={handleMouseUp}
              >
                <Layer>
                  {image && (
                    <KonvaImage
                      image={image}
                      x={0}
                      y={0}
                      width={displayW}
                      height={displayH}
                    />
                  )}
                  {boxes.map((b) => (
                    <Rect
                      key={b.id}
                      id={b.id}
                      x={b.x}
                      y={b.y}
                      width={b.width}
                      height={b.height}
                      stroke={selectedId === b.id ? '#4f46e5' : '#16a34a'}
                      strokeWidth={2}
                      fill="rgba(79,70,229,0.15)"
                      draggable
                      onClick={() => setSelectedId(b.id)}
                      onTap={() => setSelectedId(b.id)}
                      onDragEnd={(e) => {
                        setBoxes((bs) =>
                          bs.map((box) =>
                            box.id === b.id
                              ? { ...box, x: e.target.x(), y: e.target.y() }
                              : box,
                          ),
                        )
                      }}
                      onTransformEnd={(e) => {
                        const node = e.target
                        const newW = Math.max(5, node.width() * node.scaleX())
                        const newH = Math.max(5, node.height() * node.scaleY())
                        setBoxes((bs) =>
                          bs.map((box) =>
                            box.id === b.id
                              ? {
                                  ...box,
                                  x: node.x(),
                                  y: node.y(),
                                  width: newW,
                                  height: newH,
                                }
                              : box,
                          ),
                        )
                        node.scaleX(1)
                        node.scaleY(1)
                      }}
                    />
                  ))}
                  <Transformer ref={transformerRef} rotateEnabled={false} boundBoxFunc={(oldBox, newBox) => {
                    if (newBox.width < 5 || newBox.height < 5) return oldBox
                    return newBox
                  }} />
                </Layer>
              </Stage>
            </div>
          ) : (
            <div className="h-64 flex items-center justify-center text-gray-400 border border-dashed border-gray-300 rounded">
              请先上传图片
            </div>
          )}

          {/* 选中框信息 */}
          {selectedBox && (
            <div className="mt-3 p-3 bg-gray-50 rounded text-sm">
              <div className="font-semibold text-gray-700 mb-1">当前框信息</div>
              <div className="grid grid-cols-2 gap-2 text-xs text-gray-600 mb-2">
                <div>
                  显示坐标：x={Math.round(selectedBox.x)}, y={Math.round(selectedBox.y)}
                </div>
                <div>
                  显示尺寸：{Math.round(selectedBox.width)} × {Math.round(selectedBox.height)}
                </div>
                <div>
                  原图坐标：x={Math.round(selectedBox.x / scale)}, y={Math.round(selectedBox.y / scale)}
                </div>
                <div>
                  原图尺寸：{Math.round(selectedBox.width / scale)} × {Math.round(selectedBox.height / scale)}
                </div>
              </div>
              <button
                onClick={() => handleSaveBox(selectedBox)}
                className="px-3 py-1 text-sm bg-green-600 text-white rounded hover:bg-green-700"
              >
                保存该切片到后端
              </button>
            </div>
          )}
        </div>

        {/* 右侧：已保存切片列表 */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">已保存切片</h3>
          <div className="space-y-2 max-h-[600px] overflow-auto">
            {slices.length === 0 ? (
              <div className="text-sm text-gray-400">暂无切片</div>
            ) : (
              slices.map((s) => (
                <div key={s.id} className="border border-gray-200 rounded p-2 text-xs">
                  <div className="flex items-center gap-2 mb-1">
                    <img
                      src={s.cropped_image_path}
                      alt="切片"
                      className="w-16 h-16 object-cover border border-gray-200 rounded"
                    />
                    <div className="flex-1 text-gray-600">
                      <div>
                        x:{s.x} y:{s.y}
                      </div>
                      <div>
                        {s.width}×{s.height}
                      </div>
                      <div className="text-gray-400">
                        原:{s.original_width}×{s.original_height}
                      </div>
                    </div>
                    <button
                      onClick={() => handleDeleteSlice(s)}
                      className="text-red-600 hover:underline"
                    >
                      删除
                    </button>
                  </div>
                  <div className="text-gray-400 break-all">{s.cropped_image_path}</div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
