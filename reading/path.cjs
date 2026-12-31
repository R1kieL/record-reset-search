// Optional. Refresh the first exploration in the printed guide with Node.js.
const {simulate, threshold} = require("./experiment.js");
const fs = require("node:fs");
const path = require("node:path");
const leg = simulate(174).legs[1];
const rows = leg.points.map(p =>
    [p.t, p.X, p.b, leg.m, threshold(p.b,leg.m)].map(x=>x.toFixed(9)).join(",")
);
const text = ["time,position,record,scale,return_at", ...rows, ""].join("\n");
const out = path.join(__dirname,"path-174.csv");
if (process.argv.includes("--check")) {
    if (fs.readFileSync(out,"utf8").replace(/\r\n/g,"\n") !== text) {
        throw new Error("Path 174 disagrees with the printed sample");
    }
} else fs.writeFileSync(out,text,"utf8");
console.log("Path 174, first exploration:", rows.length, "observations");
