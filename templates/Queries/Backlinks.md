categories:: [[Queries]]
tags:: #queries
description:: 通用反向連結表格查詢範本（適合複製貼入任何 MOC 主題索引頁，取代 Obsidian Backlinks.base）

- # 🔗 通用反向連結表格查詢（Backlinks）
	- #+BEGIN_NOTE
	  將下方查詢區塊複製貼入任何主題索引頁（MOC），會自動列出所有提及「當前頁面」的關聯頁面。
	  #+END_NOTE
	- #+BEGIN_QUERY
	  {:title [:h4 "引用本頁的所有頁面"]
	   :query [:find (pull ?p [*])
	           :in $ ?current-page
	           :where
	           [?cp :block/name ?current-page]
	           [?b :block/refs ?cp]
	           [?b :block/page ?p]
	           [(not= ?p ?cp)]]
	   :inputs [:current-page]
	   :table-view? true}
	  #+END_QUERY
