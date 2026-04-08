{
  description = "WFF'n Proof — CLI logic game";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      devShells = forAllSystems (system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          python = pkgs.python3;
        in
        {
          default = pkgs.mkShell {
            packages = [ python ];
            shellHook = ''
              echo "WFF'n Proof dev shell — Python $(python3 --version 2>&1 | cut -d' ' -f2)"
              echo "Run: python3 main.py"
            '';
          };
        }
      );
    };
}
