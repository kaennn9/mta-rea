// ExportDecomp.java — Ghidra headless post-script.
//
// Writes a complete, self-describing export of one program:
//   _meta.json          program identity, image base, language, counts
//   _functions.tsv      address, name, namespace, size, params, flags
//   _imports.tsv        library, symbol, address
//   _exports.tsv        address, name
//   _strings.tsv        address, length, type, value, xref_count, first_xref
//   _xrefs.tsv          from_addr, from_func, to_addr, to_func, type
//   _callgraph.tsv      caller_func, callee_func
//   decompiled/*.c      one decompiled function per file
//
// Usage (from analyzeHeadless -postScript):
//   ExportDecomp.java <outputDir> [maxFunctions]
//@category REA
import java.io.File;
import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileOptions;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.data.DataUtilities;
import ghidra.program.model.listing.Data;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.program.model.listing.Listing;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;
import ghidra.program.model.symbol.Symbol;
import ghidra.program.model.symbol.SymbolIterator;
import ghidra.program.model.symbol.SymbolTable;

public class ExportDecomp extends GhidraScript {

    private static String safe(String s) {
        if (s == null) return "";
        StringBuilder b = new StringBuilder();
        for (char c : s.toCharArray()) {
            if (Character.isLetterOrDigit(c) || c == '_' || c == '-' || c == '.') b.append(c);
            else b.append('_');
        }
        String r = b.toString();
        return r.length() > 80 ? r.substring(0, 80) : r;
    }

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        String outDir = args.length > 0 ? args[0] : "/tmp/export";
        int maxFuncs = args.length > 1 ? Integer.parseInt(args[1]) : 100000;

        File root = new File(outDir);
        File decDir = new File(root, "decompiled");
        root.mkdirs();
        decDir.mkdirs();

        println("exporting " + currentProgram.getName() + " -> " + outDir);

        // ---- meta ----------------------------------------------------------
        PrintWriter meta = new PrintWriter(new File(root, "_meta.json"), "UTF-8");
        meta.println("{");
        meta.println("  \"program\": " + q(currentProgram.getName()) + ",");
        meta.println("  \"executable_path\": " + q(currentProgram.getExecutablePath()) + ",");
        meta.println("  \"md5\": " + q(currentProgram.getExecutableMD5()) + ",");
        meta.println("  \"sha256\": " + q(currentProgram.getExecutableSHA256()) + ",");
        meta.println("  \"format\": " + q(currentProgram.getExecutableFormat()) + ",");
        meta.println("  \"language\": " + q(currentProgram.getLanguageID().toString()) + ",");
        meta.println("  \"compiler\": " + q(currentProgram.getCompilerSpec().getCompilerSpecID().toString()) + ",");
        meta.println("  \"image_base\": " + q(currentProgram.getImageBase().toString()) + ",");
        meta.println("  \"created\": " + q(currentProgram.getCreationDate().toString()) + ",");
        meta.println("  \"function_count\": " + currentProgram.getFunctionManager().getFunctionCount() + ",");
        meta.println("  \"symbol_count\": " + currentProgram.getSymbolTable().getNumSymbols() + ",");
        meta.println("  \"defined_data_count\": " + currentProgram.getListing().getNumDefinedData());
        meta.println("}");
        meta.close();

        // ---- functions -----------------------------------------------------
        PrintWriter fw = new PrintWriter(new File(root, "_functions.tsv"), "UTF-8");
        fw.println("address\tname\tnamespace\tsize\tparams\tthunk\texternal\tentry");
        FunctionIterator fit = currentProgram.getFunctionManager().getFunctions(true);
        List<Function> funcs = new ArrayList<>();
        while (fit.hasNext()) {
            Function f = fit.next();
            funcs.add(f);
            fw.println(String.join("\t",
                f.getEntryPoint().toString(),
                f.getName(),
                f.getParentNamespace().getName(true),
                Long.toString(f.getBody().getNumAddresses()),
                Integer.toString(f.getParameterCount()),
                Boolean.toString(f.isThunk()),
                Boolean.toString(f.isExternal()),
                Boolean.toString(f.isInline())));
        }
        fw.close();
        println("functions: " + funcs.size());

        // ---- imports / exports --------------------------------------------
        PrintWriter iw = new PrintWriter(new File(root, "_imports.tsv"), "UTF-8");
        iw.println("library\tsymbol\taddress");
        PrintWriter ew = new PrintWriter(new File(root, "_exports.tsv"), "UTF-8");
        ew.println("address\tname");
        SymbolTable st = currentProgram.getSymbolTable();
        SymbolIterator si = st.getAllSymbols(true);
        while (si.hasNext()) {
            Symbol s = si.next();
            if (s.isExternal()) {
                iw.println(s.getParentNamespace().getName() + "\t" + s.getName() + "\t" + s.getAddress());
            }
            if (s.isGlobal() && !s.isExternal()) {
                ew.println(s.getAddress() + "\t" + s.getName());
            }
        }
        iw.close();
        ew.close();

        // ---- strings with xrefs -------------------------------------------
        PrintWriter sw = new PrintWriter(new File(root, "_strings.tsv"), "UTF-8");
        sw.println("address\tlength\ttype\tvalue\txref_count\tfirst_xref");
        Listing listing = currentProgram.getListing();
        int strCount = 0;
        for (Data d : listing.getDefinedData(true)) {
            if (!d.hasStringValue()) continue;
            Object v = d.getValue();
            if (v == null) continue;
            String text = v.toString().replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r");
            if (text.length() > 400) text = text.substring(0, 400) + "...";
            ReferenceIterator refs = currentProgram.getReferenceManager().getReferencesTo(d.getAddress());
            int n = 0;
            String first = "";
            while (refs.hasNext()) {
                Reference r = refs.next();
                if (n == 0) first = r.getFromAddress().toString();
                n++;
            }
            sw.println(d.getAddress() + "\t" + d.getLength() + "\t" + d.getDataType().getName() + "\t"
                + text + "\t" + n + "\t" + first);
            strCount++;
        }
        sw.close();
        println("strings: " + strCount);

        // ---- xrefs + callgraph --------------------------------------------
        PrintWriter xw = new PrintWriter(new File(root, "_xrefs.tsv"), "UTF-8");
        xw.println("from_addr\tfrom_func\tto_addr\tto_func\ttype");
        PrintWriter cw = new PrintWriter(new File(root, "_callgraph.tsv"), "UTF-8");
        cw.println("caller\tcallee");
        Set<String> edges = new HashSet<>();
        for (Function f : funcs) {
            ReferenceIterator refs = currentProgram.getReferenceManager().getReferencesFrom(f.getEntryPoint());
            // walk the body for call references
            for (Address a : f.getBody().getAddresses(true)) {
                ReferenceIterator rr = currentProgram.getReferenceManager().getReferencesFrom(a);
                while (rr.hasNext()) {
                    Reference r = rr.next();
                    if (!r.getReferenceType().isCall() && !r.getReferenceType().isJump()) continue;
                    Function target = currentProgram.getFunctionManager().getFunctionAt(r.getToAddress());
                    String tn = target != null ? target.getName() : r.getToAddress().toString();
                    xw.println(a + "\t" + f.getName() + "\t" + r.getToAddress() + "\t" + tn + "\t"
                        + r.getReferenceType().getName());
                    String key = f.getName() + "\t" + tn;
                    if (edges.add(key)) cw.println(key);
                }
            }
            if (refs.hasNext()) { /* entry-point refs are covered by the body walk */ }
        }
        xw.close();
        cw.close();
        println("call edges: " + edges.size());

        // ---- decompile -----------------------------------------------------
        DecompInterface di = new DecompInterface();
        DecompileOptions opts = new DecompileOptions();
        di.setOptions(opts);
        if (!di.openProgram(currentProgram)) {
            println("!! decompiler failed to open program");
            return;
        }

        PrintWriter idx = new PrintWriter(new File(root, "_decompiled_index.tsv"), "UTF-8");
        idx.println("address\tname\tfile\tstatus");

        int done = 0, failed = 0;
        long t0 = System.currentTimeMillis();
        for (Function f : funcs) {
            if (f.isExternal() || f.isThunk()) continue;
            if (done >= maxFuncs) break;
            if (monitor.isCancelled()) break;
            String base = f.getEntryPoint().toString().replace(":", "_") + "_" + safe(f.getName());
            File of = new File(decDir, base + ".c");
            try {
                DecompileResults res = di.decompileFunction(f, 60, monitor);
                if (res != null && res.decompileCompleted() && res.getDecompiledFunction() != null) {
                    try (PrintWriter pw = new PrintWriter(of, "UTF-8")) {
                        pw.println("// " + f.getName() + " @ " + f.getEntryPoint()
                            + "  size=" + f.getBody().getNumAddresses()
                            + "  params=" + f.getParameterCount());
                        pw.println("// callers: " + callerNames(f));
                        pw.println(res.getDecompiledFunction().getC());
                    }
                    idx.println(f.getEntryPoint() + "\t" + f.getName() + "\t" + of.getName() + "\tok");
                    done++;
                } else {
                    idx.println(f.getEntryPoint() + "\t" + f.getName() + "\t\tfailed");
                    failed++;
                }
            } catch (Exception e) {
                idx.println(f.getEntryPoint() + "\t" + f.getName() + "\t\terror:" + safe(e.toString()));
                failed++;
            }
            if (done % 200 == 0 && done > 0) {
                println("  decompiled " + done + " (" + ((System.currentTimeMillis() - t0) / 1000) + "s)");
            }
        }
        idx.close();
        di.dispose();
        println("decompiled ok=" + done + " failed=" + failed);
    }

    private String callerNames(Function f) {
        StringBuilder sb = new StringBuilder();
        Set<Function> callers = f.getCallingFunctions(monitor);
        int i = 0;
        for (Function c : callers) {
            if (i++ > 0) sb.append(", ");
            sb.append(c.getName());
            if (i > 12) { sb.append(", ..."); break; }
        }
        return sb.toString();
    }

    private String q(String s) {
        if (s == null) return "null";
        return "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"") + "\"";
    }
}
