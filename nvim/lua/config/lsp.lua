-- Enables Pyright (for Python)
vim.lsp.config("basedpyright", {
    cmd = { "basedpyright-langserver", "--stdio" },
    filetypes = { "python" },
    root_markers = {
        "pyrightconfig.json",
        "pyproject.toml",
        "requirements.txt",
        ".git",
    },
})

vim.lsp.enable("basedpyright")

-- QML LSP
vim.lsp.config("qmlls", {
  cmd = { "qmlls6" },
  filetypes = { "qml", "qmljs" },
  root_markers = { ".qmlls.ini", "CMakeLists.txt", "qmldir", "shell.qml", ".git" },
})

vim.lsp.enable("qmlls")


-- Enable native LSP autocompletion
vim.api.nvim_create_autocmd("LspAttach", {
    callback = function(args)
        local client = vim.lsp.get_client_by_id(args.data.client_id)

        if client and client:supports_method("textDocument/completion") then
            vim.lsp.completion.enable(true, client.id, args.buf, {
                autotrigger = true,
            })
        end
    end,
})

-- Automatically display diagnostics when the cursor rests
vim.api.nvim_create_autocmd("CursorHold", {
    callback = function()
        vim.diagnostic.open_float(nil, {
            focus = false,
            scope = "cursor",
            border = "rounded",
            source = "if_many",
        })
    end,
})
-- Wait 500 milliseconds before showing diagnostics
vim.opt.updatetime = 500
