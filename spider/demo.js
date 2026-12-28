// 演示用 QuickJS 爬虫：只包含公开开放素材。
// 仅用于验证“配置 -> 分类 -> 详情 -> 播放”链路，正式使用请替换成你自己的源。
// 需要影视TV（FongMi）并安装 QuickJS 模块；影视仓/原版 TVBox 不支持 ./xxx.js 这种写法。

import {Spider} from "catvod";

const PAGE_SIZE = 12;

const CATALOG = [
  {
    id: "big-buck-bunny",
    name: "大雄兔（Big Buck Bunny）",
    genre: "动画",
    year: "2008",
    area: "荷兰",
    remark: "全片 · CC BY 3.0",
    episode: "正片",
    pic: "https://media.w3.org/2010/05/bunny/poster.png",
    url: "https://media.w3.org/2010/05/bunny/movie.mp4",
    content:
      "Blender 基金会开放电影，知识共享署名 3.0（CC BY 3.0）。" +
      "这里只用来验证配置、爬虫和播放链路。"
  },
  {
    id: "sintel",
    name: "辛特尔（Sintel）",
    genre: "动画",
    year: "2010",
    area: "荷兰",
    remark: "预告片 · CC BY 3.0",
    episode: "预告片",
    pic: "https://media.w3.org/2010/05/sintel/poster.png",
    url: "https://media.w3.org/2010/05/sintel/trailer.mp4",
    content:
      "Blender 基金会开放电影《Sintel》的预告片，知识共享署名 3.0（CC BY 3.0）。" +
      "这里只用来验证配置、爬虫和播放链路。"
  },
  {
    id: "flower",
    name: "花（Flower）",
    genre: "短片",
    remark: "短片 · CC0",
    episode: "正片",
    url: "https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4",
    content:
      "MDN 提供的 CC0 视频测试片。这里只用来验证配置、爬虫和播放链路。"
  }
];

export default class Demo extends Spider {
  // 首页分类
  homeContent(filter) {
    return {
      class: [
        {type_id: "all", type_name: "全部"},
        {type_id: "动画", type_name: "动画"},
        {type_id: "短片", type_name: "短片"}
      ]
    };
  }

  // 首页推荐
  homeVideoContent() {
    return {list: CATALOG.map((item) => this.card(item))};
  }

  // 分类 / 翻页
  categoryContent(tid, pg, filter, extend) {
    const list = tid === "all" ? CATALOG : CATALOG.filter((item) => item.genre === tid);
    return this.page(list.map((item) => this.card(item)), pg);
  }

  // 详情（点进卡片）
  detailContent(ids) {
    const items = [];
    for (const id of ids) {
      const item = CATALOG.find((x) => x.id === id);
      if (!item) continue;
      const detail = this.card(item);
      detail.vod_content = item.content;
      detail.vod_year = item.year || "";
      detail.vod_area = item.area || "";
      detail.vod_play_from = "演示线路";
      detail.vod_play_url = item.episode + "$" + item.id;
      items.push(detail);
    }
    return {list: items};
  }

  // 搜索
  searchContent(key, quick, pg) {
    const keyword = String(key || "").trim().toLowerCase();
    if (!keyword) return this.page([], pg);
    const list = CATALOG.filter((item) => {
      const haystack = [item.name, item.genre, item.content].join(" ").toLowerCase();
      return haystack.includes(keyword);
    });
    return this.page(list.map((item) => this.card(item)), pg);
  }

  // 播放：把演示 ID 换成真实 MP4 地址
  playerContent(flag, id, vipFlags) {
    const item = CATALOG.find((x) => x.id === id);
    if (!item) return {parse: 0, msg: "找不到这个演示视频"};
    return {parse: 0, url: item.url};
  }

  card(item) {
    const card = {
      vod_id: item.id,
      vod_name: item.name,
      vod_remarks: item.remark,
      style: {type: "rect", ratio: 1.78}
    };
    if (item.pic) card.vod_pic = item.pic;
    return card;
  }

  page(items, pg) {
    const page = Math.max(1, parseInt(pg, 10) || 1);
    const pagecount = Math.max(1, Math.ceil(items.length / PAGE_SIZE));
    return {
      list: items.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE),
      pagecount
    };
  }
}
